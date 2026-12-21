import networkx as nx
from fastapi.testclient import TestClient

from app.main import app
from app.services.dag_rules import (
    audit_pedagogical_rules,
    check_atomic_title,
    check_learning_material_depth,
)
from app.services.seed_data import SEED_EDGES, SEED_NODES
from app.services.seed_nodes_optimization import (
    OPTIMIZATION_PAPER_EDGES,
    OPTIMIZATION_PAPER_NODES,
)


def test_seed_dag_is_strictly_acyclic_and_complete():
    g = nx.DiGraph()
    node_ids = {n["id"] for n in SEED_NODES}
    assert len(node_ids) == len(SEED_NODES) >= 75

    for n in SEED_NODES:
        g.add_node(n["id"])
        assert n["summary"], f"{n['id']} missing summary"
        assert n["learning_material"], f"{n['id']} missing learning_material"
        assert len(n["resources"]) >= 1, f"{n['id']} missing resources"

    for src, tgt, _, _ in SEED_EDGES:
        assert src in node_ids, f"Missing source node {src}"
        assert tgt in node_ids, f"Missing target node {tgt}"
        g.add_edge(src, tgt)

    assert nx.is_directed_acyclic_graph(g), "Seed graph contains a cycle!"


def test_health_and_seeded_graph():
    with TestClient(app) as client:
        r = client.get("/api/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

        g = client.get("/api/graph")
        assert g.status_code == 200
        payload = g.json()
        assert payload["stats"]["total_nodes"] >= 75
        assert payload["stats"]["total_edges"] >= 140
        assert "High School Math" in payload["domains"]
        assert "Frontier Research" in payload["domains"]

        detail = client.get("/api/nodes/flash-attention-3")
        assert detail.status_code == 200
        d = detail.json()
        assert len(d["learning_material"]) > 50
        assert len(d["prerequisites_detail"]) >= 1
        assert d["prerequisites_detail"][0]["rationale"]


def test_search_and_learning_path_frontier_pruning():
    with TestClient(app) as client:
        res = client.get("/api/nodes/search", params={"q": "flashattention-3"})
        assert res.status_code == 200
        items = res.json()
        assert len(items) >= 1
        assert items[0]["node"]["id"] == "flash-attention-3"

        learner = client.post("/api/learners", json={"display_name": "Alice"}).json()
        token = learner["share_token"]

        p1 = client.post(
            f"/api/learners/{token}/path",
            json={"target_ids": ["flash-attention-3"]},
        ).json()
        initial_remaining = p1["remaining_nodes"]
        assert initial_remaining >= 12
        assert p1["steps"][0]["node"]["domain"] == "High School Math"
        assert p1["steps"][-1]["node"]["id"] == "flash-attention-3"

        updated = client.put(
            f"/api/learners/{token}/mastery",
            json={
                "updates": [
                    {
                        "concept_id": "flash-attention",
                        "status": "known",
                        "cascade_prerequisites": True,
                    }
                ]
            },
        ).json()
        assert updated["mastery"]["flash-attention"] == "known"
        assert updated["mastery"]["scaled-dot-product-attention"] == "known"

        p2 = client.post(
            f"/api/learners/{token}/path",
            json={"target_ids": ["flash-attention-3"]},
        ).json()
        assert p2["remaining_nodes"] == 1
        assert p2["steps"][0]["node"]["id"] == "flash-attention-3"


def test_cycle_rejection_and_bulk_ingestion():
    with TestClient(app) as client:
        bad = client.post(
            "/api/edges",
            json={
                "source_id": "flash-attention-3",
                "target_id": "fractions-ratios",
            },
        )
        assert bad.status_code == 400

        job = client.post(
            "/api/ingestion/jobs",
            json={
                "mode": "topic",
                "title": "Causal Inference",
                "input_payload": "Do-Calculus",
                "domain_hint": "Mathematics",
                "auto_commit": False,
                "provider": "heuristic",
            },
        )
        assert job.status_code == 202
        job_id = job.json()["id"]

        fetched = client.get(f"/api/ingestion/jobs/{job_id}").json()
        assert fetched["status"] == "preview_ready"
        assert fetched["validation_report"]["dag_valid"] is True
        assert fetched["validation_report"]["new_nodes_count"] >= 3

        committed = client.post(f"/api/ingestion/jobs/{job_id}/commit").json()
        assert committed["status"] == "committed"


def test_adaptive_diagnostic():
    with TestClient(app) as client:
        learner = client.post("/api/learners", json={"display_name": "Bob"}).json()
        token = learner["share_token"]

        diag = client.post(
            f"/api/learners/{token}/diagnostic",
            json={"target_id": "kv-caching", "count": 2},
        )
        assert diag.status_code == 200
        prompts = diag.json()
        assert len(prompts) >= 1
        assert prompts[0]["information_gain"] > 0


def test_keyword_backtrack_to_anchors_and_path():
    with TestClient(app) as client:
        res = client.post(
            "/api/ingestion/backtrack",
            json={
                "keyword": "Kalman Filter",
                "max_new_nodes": 6,
                "auto_commit": True,
                "provider": "heuristic",
            },
        )
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "committed"
        assert data["target_node_id"] == "kalman-filter"
        assert len(data["added_nodes"]) >= 2
        assert len(data["connected_anchor_ids"]) >= 1
        assert any(
            anchor in data["connected_anchor_ids"]
            for anchor in ("linear-state-space-models", "bayes-theorem")
        )

        # Verify we can immediately trace a full path from HS math to Kalman Filter
        learner = client.post("/api/learners", json={"display_name": "Carol"}).json()
        path = client.post(
            f"/api/learners/{learner['share_token']}/path",
            json={"target_ids": ["kalman-filter"]},
        ).json()
        assert path["remaining_nodes"] >= 8
        assert path["steps"][0]["node"]["domain"] == "High School Math"
        assert path["steps"][-1]["node"]["id"] == "kalman-filter"


def test_dag_quality_rules_and_manuscript_ingestion():
    # Rule 1: overloaded title detection
    assert check_atomic_title("FlashAttention") is None
    assert check_atomic_title("Linear Algebra, Probability, Optimization, and Deep Learning") is not None

    # Rule 3: implausible jump detection
    audit = audit_pedagogical_rules(
        existing_nodes={"matrices": type("N", (), {"difficulty": 2, "title": "Matrices"})()},
        new_nodes=[{"id": "frontier-x", "title": "Frontier X", "difficulty": 5}],
        new_edges=[{"source_id": "matrices", "target_id": "frontier-x"}],
        max_difficulty_jump=1,
    )
    assert audit["rules_passed"] is False
    assert len(audit["implausible_jumps"]) == 1
    assert audit["implausible_jumps"][0]["difficulty_gap"] == 3

    # Full manuscript ingestion endpoint (recursive 1-step backtracking)
    sample_paper = """
    Multi-Head Latent Attention (MLA)

    Abstract
    Standard Multi-Head Attention and KV Cache are bottlenecked by HBM bandwidth.
    We introduce Multi-Head Latent Attention (MLA) with Decoupled RoPE.

    1. Low-Rank KV Compression
    Projects hidden states into a compressed latent vector before caching.

    2. Matrix Absorption in Inference
    Absorbs up-projection matrices directly into query and output projections.
    """
    with TestClient(app) as client:
        res = client.post(
            "/api/ingestion/manuscript",
            data={
                "title": "Multi-Head Latent Attention (MLA)",
                "text_content": sample_paper,
                "max_total_nodes": "10",
                "auto_commit": "true",
                "provider": "heuristic",
            },
        )
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "committed"
        assert body["pedagogical_audit"]["rules_passed"] is True
        assert body["pedagogical_audit"]["max_difficulty_jump_observed"] <= 1
        assert len(body["extracted_nodes"]) >= 2

        # Phase 1 marks newly extracted manuscript concepts as `unsatisfied`
        unsat_before = client.get("/api/ingestion/unsatisfied").json()
        assert len(unsat_before) >= 2

        # Phase 2: Dependency Cleanup Job resolves a batch of unsatisfied nodes without duplicates
        resolved = client.post(
            "/api/ingestion/resolve-unsatisfied",
            json={"batch_size": 5, "provider": "heuristic"},
        )
        assert resolved.status_code == 200
        rdata = resolved.json()
        assert len(rdata["newly_satisfied_ids"]) >= 2
        assert rdata["remaining_unsatisfied_count"] < len(unsat_before)


def test_optimization_paper_nodes_strictly_obey_all_5_rules():
    diff_by_id = {n["id"]: n["difficulty"] for n in SEED_NODES}

    # Rule 1 & Rule 5: Atomic single-topic titles and substantive learning material
    for n in OPTIMIZATION_PAPER_NODES:
        assert check_atomic_title(n["title"]) is None, f"Overloaded title: {n['title']}"
        assert check_learning_material_depth(n["learning_material"], min_words=80) is None, (
            f"Thin learning material on {n['id']}"
        )

    # Rule 3: Every single new edge must be a feasible 1-step leap (gap <= 1)
    for src, tgt, _, rationale in OPTIMIZATION_PAPER_EDGES:
        assert src in diff_by_id, f"Missing source {src}"
        assert tgt in diff_by_id, f"Missing target {tgt}"
        gap = diff_by_id[tgt] - diff_by_id[src]
        assert gap <= 1, f"Implausible jump {src} (Lv.{diff_by_id[src]}) -> {tgt} (Lv.{diff_by_id[tgt]})"
        assert rationale

    # Verify full path from High School Math to paper's headline results
    with TestClient(app) as client:
        learner = client.post("/api/learners", json={"display_name": "PaperReader"}).json()
        for target in ("recursive-objective-witness-f-join", "quintic-heavy-ball-block-b2"):
            path = client.post(
                f"/api/learners/{learner['share_token']}/path",
                json={"target_ids": [target]},
            ).json()
            assert path["remaining_nodes"] >= 15
            assert path["steps"][0]["node"]["domain"] == "High School Math"
            assert path["steps"][-1]["node"]["id"] == target


def test_arxiv_frontier_5_domains_obey_all_5_rules():
    """Verify all 28 concepts across 5 landmark arXiv papers obey all 5 DAGpedia rules."""
    import networkx as nx
    from app.services.seed_data import SEED_EDGES, SEED_NODES
    from app.services.seed_nodes_arxiv_frontier import (
        ARXIV_FRONTIER_EDGES,
        ARXIV_FRONTIER_NODES,
    )

    diff_by_id = {n["id"]: n["difficulty"] for n in SEED_NODES}
    G = nx.DiGraph()
    for n in SEED_NODES:
        G.add_node(n["id"])
    for s, t, _, _ in SEED_EDGES:
        G.add_edge(s, t)
    assert nx.is_directed_acyclic_graph(G)

    # Rule 1 & Rule 5: Atomic concepts with rich 4-section material & real references
    for n in ARXIV_FRONTIER_NODES:
        assert check_atomic_title(n["title"]) is None, f"Overloaded title: {n['title']}"
        assert check_learning_material_depth(n["learning_material"], min_words=80) is None, (
            f"Thin material on {n['id']}"
        )
        assert len(n["resources"]) >= 2, f"Expected >=2 citations/resources on {n['id']}"

    # Rule 2 & Rule 3: Strictly 1-step leaps (gap <= 1) and ZERO redundant shortcuts
    for src, tgt, _, rationale in ARXIV_FRONTIER_EDGES:
        assert src in diff_by_id, f"Missing source {src}"
        assert tgt in diff_by_id, f"Missing target {tgt}"
        gap = diff_by_id[tgt] - diff_by_id[src]
        assert gap <= 1, f"Implausible jump {src} (Lv.{diff_by_id[src]}) -> {tgt} (Lv.{diff_by_id[tgt]})"
        assert rationale
        G.remove_edge(src, tgt)
        assert not nx.has_path(G, src, tgt), f"Redundant transitive edge {src} -> {tgt}"
        G.add_edge(src, tgt)

    # Rule 4: Full paths from High School Math to all 5 domain frontier targets
    with TestClient(app) as client:
        learner = client.post("/api/learners", json={"display_name": "ArxivExplorer"}).json()
        for target in (
            "reasoning-distillation",
            "bivariate-bicycle-codes",
            "protein-ensemble-flow-matching",
            "fractional-chern-insulator",
            "dynamical-dark-energy-bao-constraints",
        ):
            path = client.post(
                f"/api/learners/{learner['share_token']}/path",
                json={"target_ids": [target]},
            ).json()
            assert path["remaining_nodes"] >= 10
            assert path["steps"][0]["node"]["domain"] == "High School Math"
            assert path["steps"][-1]["node"]["id"] == target


def test_entire_dagpedia_graph_zero_gaps_and_zero_redundant_edges():
    """Global invariant: EVERY edge in the entire DAGpedia graph has gap <= 1 and zero transitive redundancy."""
    import networkx as nx
    from app.services.seed_data import SEED_EDGES, SEED_NODES

    nodes = {n["id"]: n for n in SEED_NODES}
    G = nx.DiGraph()
    for n in SEED_NODES:
        G.add_node(n["id"])
    for s, t, _, _ in SEED_EDGES:
        G.add_edge(s, t)

    assert nx.is_directed_acyclic_graph(G)
    for s, t, _, _ in SEED_EDGES:
        gap = nodes[t]["difficulty"] - nodes[s]["difficulty"]
        assert gap <= 1, f"Implausible jump {s} (Lv.{nodes[s]['difficulty']}) -> {t} (Lv.{nodes[t]['difficulty']})"
        G.remove_edge(s, t)
        assert not nx.has_path(G, s, t), f"Redundant transitive edge {s} -> {t}"
        G.add_edge(s, t)

    # Verify FLRW Metric has deep Relativity + Riemannian Geometry + Calculus ancestry
    flrw_ancestors = nx.ancestors(G, "flrw-metric-friedmann-equations")
    for expected in (
        "einstein-field-equations",
        "special-relativity-minkowski",
        "riemannian-geometry-metric-tensors",
        "lagrangian-mechanics",
        "newtonian-mechanics-gravity",
    ):
        assert expected in flrw_ancestors, f"Missing {expected} in FLRW ancestry"


def test_hierarchical_leiden_clustering_and_expand():
    """Verify organic Leiden clustering, cached LLM naming, and lazy cluster expansion."""
    with TestClient(app) as client:
        res = client.get("/api/graph/clusters?level=0")
        assert res.status_code == 200
        data = res.json()
        assert data["total_concepts"] >= 180
        assert 5 <= len(data["clusters"]) <= 28
        assert len(data["edges"]) >= 10
        assert data["llm_named_count"] >= 1  # untouched seed clusters hit seed_cluster_cache.json

        # Every concept is assigned to exactly one Level-0 cluster
        covered = sum(c["node_count"] for c in data["clusters"])
        assert covered == data["total_concepts"]

        # Strict-DAG guarantee: ZERO quotient cycles and ZERO reverse edges at Level 0
        import networkx as nx
        q0 = nx.DiGraph()
        for c in data["clusters"]:
            q0.add_node(c["id"])
        for e in data["edges"]:
            assert e["reverse_edge_count"] == 0, f"Bidirectional edge {e}"
            q0.add_edge(e["source_id"], e["target_id"])
        assert nx.is_directed_acyclic_graph(q0)

        # Ordered monotonically by mean topological depth
        depths = [c["mean_depth"] for c in data["clusters"]]
        assert depths == sorted(depths)

        # Expand a macro cluster with sub-clusters and verify Level 1 is ALSO a strict DAG
        macro_with_subs = next(c for c in data["clusters"] if c["child_cluster_ids"])
        exp = client.get(f"/api/graph/clusters/{macro_with_subs['id']}/expand")
        assert exp.status_code == 200
        exp_data = exp.json()
        assert len(exp_data["child_clusters"]) >= 2
        q1 = nx.DiGraph()
        for sc in exp_data["child_clusters"]:
            q1.add_node(sc["id"])
        for e in exp_data["child_cluster_edges"]:
            assert e["reverse_edge_count"] == 0
            q1.add_edge(e["source_id"], e["target_id"])
        assert nx.is_directed_acyclic_graph(q1)

        # Expand directly to leaf concept cards
        leaf_exp = client.get(f"/api/graph/clusters/{macro_with_subs['id']}/expand?leaf=true")
        assert leaf_exp.status_code == 200
        leaf_data = leaf_exp.json()
        assert len(leaf_data["nodes"]) == macro_with_subs["node_count"]
        assert len(leaf_data["edges"]) >= 1

        # Rebuild without LLM preserves cached LLM titles
        reb = client.post("/api/graph/clusters/rebuild", json={"use_llm": False})
        assert reb.status_code == 200
        assert reb.json()["llm_named_count"] == data["llm_named_count"]


def test_local_pathway_window_and_random_spotlight():
    """Verify O(depth) bounded local pathway window & random spotlight endpoints."""
    with TestClient(app) as client:
        rnd = client.get("/api/nodes/random/spotlight?min_difficulty=4&spine_len=4")
        assert rnd.status_code == 200
        rdata = rnd.json()
        assert rdata["focus"]["difficulty"] >= 4
        assert len(rdata["spine"]) >= 1
        assert len(rdata["spine"]) <= 4
        assert rdata["total_ancestors"] >= len(rdata["spine"])

        # Walk backward into the earliest visible spine card
        prev_id = rdata["spine"][0]["id"]
        stepped = client.get(f"/api/nodes/{prev_id}/pathway?spine_len=4")
        assert stepped.status_code == 200
        sdata = stepped.json()
        assert sdata["focus"]["id"] == prev_id
        assert len(sdata["unlocks"]) >= 1




