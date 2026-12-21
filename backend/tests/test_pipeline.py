"""Tests for DAGpedia's ongoing knowledge update pipeline (zero LLM / zero network cost)."""

import asyncio
import networkx as nx
from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.models import ConceptNode
from app.services.graph_engine import load_graph_from_db
from app.services.pipeline import parse_arxiv_atom_xml, run_pipeline_task


SAMPLE_ARXIV_ATOM_XML = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/2601.04201v2</id>
    <published>2026-01-12T18:00:00Z</published>
    <title>
      Spectral Preconditioning for Structured State Space Models
    </title>
    <summary>
      We introduce Spectral Preconditioning for long-context State Space Models,
      combining Cauchy kernel factorization with selective scan discretization
      to achieve stable linear-time sequence training.
    </summary>
    <author><name>Ada Lovelace</name></author>
    <author><name>Alan Turing</name></author>
  </entry>
</feed>
"""


def test_parse_arxiv_atom_xml():
    papers = parse_arxiv_atom_xml(SAMPLE_ARXIV_ATOM_XML)
    assert len(papers) == 1
    p = papers[0]
    assert p["arxiv_id"] == "2601.04201"
    assert p["url"] == "https://arxiv.org/abs/2601.04201"
    assert p["title"] == "Spectral Preconditioning for Structured State Space Models"
    assert p["authors"] == ["Ada Lovelace", "Alan Turing"]
    assert p["published"] == "2026-01-12"


def test_pipeline_sources_status_and_crud():
    with TestClient(app) as client:
        st = client.get("/api/pipeline/status")
        assert st.status_code == 200
        sdata = st.json()
        assert sdata["total_nodes"] >= 200
        assert sdata["total_sources_count"] >= 7
        assert sdata["active_sources_count"] >= 1

        srcs = client.get("/api/pipeline/sources").json()
        assert any(s["id"] == "arxiv-cs-lg" for s in srcs)

        # Toggle a source
        upd = client.patch("/api/pipeline/sources/arxiv-cs-cr", json={"enabled": True, "max_papers_per_run": 2})
        assert upd.status_code == 200
        assert upd.json()["enabled"] is True
        assert upd.json()["max_papers_per_run"] == 2

        # Add custom watched query
        created = client.post(
            "/api/pipeline/sources",
            json={
                "name": "Formal Verification Lean",
                "query": 'all:"Lean 4" AND cat:cs.LO',
                "domain_hint": "Computer Science",
                "max_papers_per_run": 1,
            },
        )
        assert created.status_code == 201
        cid = created.json()["id"]
        assert client.delete(f"/api/pipeline/sources/{cid}").status_code == 200


def test_pipeline_arxiv_sync_dedup_connections_and_enrichment():
    with TestClient(app) as client:
        # 1. Run arxiv_sync with prefetched paper in heuristic mode (zero network / zero LLM cost)
        papers = parse_arxiv_atom_xml(SAMPLE_ARXIV_ATOM_XML)
        db = SessionLocal()
        try:
            run1 = asyncio.run(
                run_pipeline_task(
                    db=db,
                    task_type="arxiv_sync",
                    trigger="manual",
                    max_items=1,
                    source_ids=["arxiv-cs-lg"],
                    provider="heuristic",
                    prefetched_papers_by_source={"arxiv-cs-lg": papers},
                )
            )
            assert run1.status == "completed"
            assert run1.nodes_added >= 1
            imported_ids = run1.details["arxiv_sync"]["papers_processed"][0]["concepts_added"]
            assert len(imported_ids) >= 1

            # Verify arXiv citation was attached to imported concepts
            first_node = db.query(ConceptNode).filter(ConceptNode.id == imported_ids[0]).first()
            assert first_node is not None
            assert any("2601.04201" in r.get("url", "") for r in (first_node.resources or []))

            # Re-running sync on the exact same feed skips already-seen arXiv IDs
            run2 = asyncio.run(
                run_pipeline_task(
                    db=db,
                    task_type="arxiv_sync",
                    trigger="manual",
                    max_items=1,
                    source_ids=["arxiv-cs-lg"],
                    provider="heuristic",
                    prefetched_papers_by_source={"arxiv-cs-lg": papers},
                )
            )
            assert run2.status == "completed"
            assert run2.nodes_added == 0

            # 2. Add a thin node mentioning an existing concept via [[...]] to test connection discovery + enrichment
            thin_id = "test-thin-pipeline-concept"
            if not db.query(ConceptNode).filter(ConceptNode.id == thin_id).first():
                db.add(
                    ConceptNode(
                        id=thin_id,
                        title="Test Thin Spectral Concept",
                        domain="Mathematics",
                        subdomain="Analysis",
                        summary="Short placeholder relying on [[fourier-analysis|Fourier Analysis]].",
                        difficulty=4,
                        estimated_hours=2.0,
                        is_frontier=False,
                        satisfaction_status="satisfied",
                        keywords=["spectral", "fourier"],
                        resources=[],
                        learning_material="Uses [[fourier-analysis|Fourier Analysis]] directly.",
                    )
                )
                db.commit()

            conn_run = asyncio.run(
                run_pipeline_task(
                    db=db,
                    task_type="discover_connections",
                    trigger="manual",
                    max_items=5,
                    provider="heuristic",
                )
            )
            assert conn_run.status == "completed"
            assert conn_run.edges_added >= 1

            # Verify the full DAG remains strictly acyclic after connection discovery
            g, node_map, _ = load_graph_from_db(db)
            assert nx.is_directed_acyclic_graph(g)
            assert g.has_edge("fourier-analysis", thin_id)

            # 3. Enrich thin articles
            enr_run = asyncio.run(
                run_pipeline_task(
                    db=db,
                    task_type="enrich_articles",
                    trigger="manual",
                    max_items=5,
                    provider="heuristic",
                )
            )
            assert enr_run.status == "completed"
            assert enr_run.nodes_enriched >= 1
            enriched_ids = enr_run.details["enrich_articles"]["enriched_ids"]
            assert len(enriched_ids) >= 1
            for eid in enriched_ids:
                refreshed = db.query(ConceptNode).filter(ConceptNode.id == eid).first()
                assert refreshed is not None
                assert "### Motivation" in refreshed.learning_material
                assert "### Formal Definition" in refreshed.learning_material
        finally:
            db.close()

        # 4. Verify webhook tick endpoint + audit run list
        tick = client.post(
            "/api/pipeline/tick",
            json={"task_type": "resolve_dependencies", "max_items": 2, "provider": "heuristic"},
        )
        assert tick.status_code == 200
        assert tick.json()["trigger"] == "webhook"

        runs = client.get("/api/pipeline/runs").json()
        assert len(runs) >= 4
