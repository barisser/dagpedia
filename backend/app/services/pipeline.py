"""
Ongoing Knowledge Pipeline for DAGpedia.

Automates continuous growth and maintenance of the knowledge DAG:
1. `arxiv_sync`: Polls watched arXiv Atom feeds for recent papers and extracts
   atomic single-topic concepts (with primary arXiv citations) into the DAG.
2. `resolve_dependencies`: Runs the Phase-2 Dependency Cleanup Job on
   unsatisfied nodes so every new topic gets complete 1-step prerequisites.
3. `discover_connections`: Scans existing concepts for missing valid 1-step
   cross-domain prerequisite edges (enforcing acyclicity, gap <= 1, and
   non-redundancy).
4. `enrich_articles`: Upgrades the thinnest concept articles to full 4-section
   monograph quality with LaTeX and inline [[concept-id|Label]] wiki links.
5. `rebuild_clusters`: Recomputes the Strict-DAG Leiden area hierarchy.
6. `full_cycle`: Runs sync -> resolve -> discover -> enrich -> cluster rebuild.
"""

from __future__ import annotations

import asyncio
import logging
import re
import xml.etree.ElementTree as ET
from typing import Any

import httpx
import networkx as nx
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import SessionLocal
from app.models import ConceptEdge, ConceptNode, PipelineRun, PipelineSource, utcnow
from app.schemas import PipelineRunOut, PipelineSourceOut, PipelineStatusOut
from app.services.ai_provider import get_provider_status
from app.services.clustering import rebuild_clusters
from app.services.dag_rules import DAG_RULES_PROMPT_BLOCK, check_learning_material_depth
from app.services.graph_engine import load_graph_from_db, would_create_cycle
from app.services.manuscript_ingest import _call_llm_json, ingest_manuscript_recursive
from app.services.resolver_job import run_resolve_unsatisfied_job

logger = logging.getLogger(__name__)

ARXIV_API_URL = "https://export.arxiv.org/api/query"
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}

DEFAULT_PIPELINE_SOURCES: list[dict[str, Any]] = [
    {
        "id": "arxiv-cs-lg",
        "name": "arXiv Machine Learning (cs.LG)",
        "source_type": "arxiv_category",
        "query": "cat:cs.LG",
        "domain_hint": "Machine Learning",
        "enabled": True,
        "max_papers_per_run": 1,
    },
    {
        "id": "arxiv-math-oc",
        "name": "arXiv Optimization & Control (math.OC)",
        "source_type": "arxiv_category",
        "query": "cat:math.OC",
        "domain_hint": "Mathematics",
        "enabled": True,
        "max_papers_per_run": 1,
    },
    {
        "id": "arxiv-quant-ph",
        "name": "arXiv Quantum Physics (quant-ph)",
        "source_type": "arxiv_category",
        "query": "cat:quant-ph",
        "domain_hint": "Physics",
        "enabled": True,
        "max_papers_per_run": 1,
    },
    {
        "id": "arxiv-qbio-bm",
        "name": "arXiv Biomolecules (q-bio.BM)",
        "source_type": "arxiv_category",
        "query": "cat:q-bio.BM",
        "domain_hint": "Computational Biology",
        "enabled": False,
        "max_papers_per_run": 1,
    },
    {
        "id": "arxiv-cond-mat",
        "name": "arXiv Strongly Correlated Electrons (cond-mat.str-el)",
        "source_type": "arxiv_category",
        "query": "cat:cond-mat.str-el",
        "domain_hint": "Physics",
        "enabled": False,
        "max_papers_per_run": 1,
    },
    {
        "id": "arxiv-astro-co",
        "name": "arXiv Cosmology (astro-ph.CO)",
        "source_type": "arxiv_category",
        "query": "cat:astro-ph.CO",
        "domain_hint": "Astrophysics & Cosmology",
        "enabled": False,
        "max_papers_per_run": 1,
    },
    {
        "id": "arxiv-cs-cr",
        "name": "arXiv Cryptography & Security (cs.CR)",
        "source_type": "arxiv_category",
        "query": "cat:cs.CR",
        "domain_hint": "Computer Science",
        "enabled": False,
        "max_papers_per_run": 1,
    },
]


def seed_default_pipeline_sources(db: Session) -> None:
    """Idempotently populate default arXiv feed sources if table is empty."""
    existing = {row.id for row in db.query(PipelineSource.id).all()}
    added = False
    for src in DEFAULT_PIPELINE_SOURCES:
        if src["id"] not in existing:
            db.add(PipelineSource(**src))
            added = True
    if added:
        db.commit()


def serialize_source(src: PipelineSource) -> PipelineSourceOut:
    return PipelineSourceOut(
        id=src.id,
        name=src.name,
        source_type=src.source_type,
        query=src.query,
        domain_hint=src.domain_hint,
        enabled=bool(src.enabled),
        max_papers_per_run=src.max_papers_per_run,
        total_papers_imported=src.total_papers_imported,
        total_concepts_added=src.total_concepts_added,
        seen_count=len(src.seen_external_ids or []),
        last_polled_at=src.last_polled_at,
    )


def serialize_run(run: PipelineRun) -> PipelineRunOut:
    return PipelineRunOut(
        id=run.id,
        task_type=run.task_type,
        trigger=run.trigger,
        status=run.status,
        provider_used=run.provider_used,
        nodes_added=run.nodes_added,
        edges_added=run.edges_added,
        nodes_enriched=run.nodes_enriched,
        summary=run.summary,
        details=run.details or {},
        error_message=run.error_message,
        started_at=run.started_at,
        finished_at=run.finished_at,
    )


def parse_arxiv_atom_xml(xml_text: str) -> list[dict[str, Any]]:
    """Parse arXiv Atom XML feed into clean structured paper metadata dicts."""
    root = ET.fromstring(xml_text)
    papers: list[dict[str, Any]] = []
    for entry in root.findall("atom:entry", ATOM_NS):
        raw_id = (entry.findtext("atom:id", default="", namespaces=ATOM_NS) or "").strip()
        if not raw_id:
            continue
        # Extract canonical arXiv ID (strip version suffix like v1)
        m = re.search(r"arxiv\.org/abs/([^/\s]+)", raw_id)
        arxiv_id = m.group(1) if m else raw_id.rsplit("/", 1)[-1]
        arxiv_id_base = re.sub(r"v\d+$", "", arxiv_id)

        title = re.sub(
            r"\s+",
            " ",
            entry.findtext("atom:title", default="", namespaces=ATOM_NS) or "",
        ).strip()
        abstract = re.sub(
            r"\s+",
            " ",
            entry.findtext("atom:summary", default="", namespaces=ATOM_NS) or "",
        ).strip()
        published = (
            entry.findtext("atom:published", default="", namespaces=ATOM_NS) or ""
        ).strip()
        authors = [
            (a.findtext("atom:name", default="", namespaces=ATOM_NS) or "").strip()
            for a in entry.findall("atom:author", ATOM_NS)
        ]
        authors = [a for a in authors if a]

        if title and abstract:
            papers.append(
                {
                    "arxiv_id": arxiv_id_base,
                    "url": f"https://arxiv.org/abs/{arxiv_id_base}",
                    "title": title,
                    "abstract": abstract,
                    "authors": authors[:6],
                    "published": published[:10],
                }
            )
    return papers


async def fetch_arxiv_feed_papers(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """Fetch recent papers from the official arXiv Atom API."""
    params = {
        "search_query": query,
        "start": 0,
        "max_results": max(1, min(15, max_results)),
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.get(
            ARXIV_API_URL,
            params=params,
            headers={"User-Agent": "DAGpedia/1.0 (https://dagpedia.com)"},
        )
        resp.raise_for_status()
        return parse_arxiv_atom_xml(resp.text)


def _is_thin_article(node: ConceptNode) -> bool:
    return check_learning_material_depth(node.learning_material or "", min_words=110) is not None


def get_pipeline_status(db: Session) -> PipelineStatusOut:
    seed_default_pipeline_sources(db)
    settings = get_settings()
    g, node_map, edges = load_graph_from_db(db)

    unsatisfied = sum(
        1
        for n in node_map.values()
        if getattr(n, "satisfaction_status", "satisfied") == "unsatisfied"
    )
    thin_count = sum(1 for n in node_map.values() if _is_thin_article(n))
    underconnected = sum(
        1
        for nid, n in node_map.items()
        if n.difficulty >= 3 and g.in_degree(nid) < 2
    )

    sources = db.query(PipelineSource).all()
    recent_runs = (
        db.query(PipelineRun)
        .order_by(PipelineRun.started_at.desc())
        .limit(15)
        .all()
    )
    return PipelineStatusOut(
        auto_scheduler_enabled=bool(settings.pipeline_auto_enabled),
        interval_minutes=settings.pipeline_interval_minutes,
        cron_secret_configured=bool(settings.pipeline_cron_secret.strip()),
        total_nodes=len(node_map),
        total_edges=len(edges),
        unsatisfied_nodes=unsatisfied,
        thin_articles_count=thin_count,
        underconnected_nodes_count=underconnected,
        active_sources_count=sum(1 for s in sources if s.enabled),
        total_sources_count=len(sources),
        recent_runs=[serialize_run(r) for r in recent_runs],
    )


async def _run_arxiv_sync_step(
    db: Session,
    max_items: int = 2,
    source_ids: list[str] | None = None,
    provider: str | None = None,
    api_key: str | None = None,
    prefetched_papers_by_source: dict[str, list[dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    """Poll enabled arXiv sources and extract atomic concepts from newly discovered papers."""
    seed_default_pipeline_sources(db)
    q = db.query(PipelineSource)
    if source_ids:
        sources = q.filter(PipelineSource.id.in_(source_ids)).all()
    else:
        sources = q.filter(PipelineSource.enabled.is_(True)).all()

    total_nodes_added = 0
    total_edges_added = 0
    papers_processed: list[dict[str, Any]] = []
    provider_used = "heuristic"

    remaining_budget = max_items
    for src in sources:
        if remaining_budget <= 0:
            break
        seen = list(src.seen_external_ids or [])
        seen_set = set(seen)

        try:
            if prefetched_papers_by_source and src.id in prefetched_papers_by_source:
                candidates = prefetched_papers_by_source[src.id]
            else:
                candidates = await fetch_arxiv_feed_papers(
                    src.query, max_results=src.max_papers_per_run + 4
                )
        except Exception as exc:
            logger.warning("arXiv fetch failed for %s: %s", src.id, exc)
            continue

        src.last_polled_at = utcnow()
        to_import = [p for p in candidates if p["arxiv_id"] not in seen_set][
            : min(src.max_papers_per_run, remaining_budget)
        ]

        for paper in to_import:
            manuscript_text = (
                f"Title: {paper['title']}\n"
                f"arXiv ID: {paper['arxiv_id']} ({paper['url']})\n"
                f"Authors: {', '.join(paper.get('authors') or [])}\n"
                f"Published: {paper.get('published', '')}\n\n"
                f"Abstract:\n{paper['abstract']}\n"
            )
            res = await ingest_manuscript_recursive(
                db=db,
                manuscript_title=paper["title"],
                manuscript_text=manuscript_text,
                domain_hint=src.domain_hint,
                max_total_nodes=4,
                auto_commit=True,
                requested_provider=provider,
                api_key_override=api_key,
            )
            provider_used = res.get("provider_used", provider_used)
            added_nodes = res.get("extracted_nodes", [])
            added_edges = res.get("extracted_edges", [])

            # Attach the primary arXiv paper citation onto every newly created concept
            paper_ref = {
                "title": f"{paper['title']} (arXiv:{paper['arxiv_id']})",
                "url": paper["url"],
                "kind": "paper",
            }
            for n_dict in added_nodes:
                nid = n_dict.get("id")
                if not nid:
                    continue
                db_node = db.query(ConceptNode).filter(ConceptNode.id == nid).first()
                if db_node:
                    refs = list(db_node.resources or [])
                    if not any(r.get("url") == paper["url"] for r in refs):
                        refs.insert(0, paper_ref)
                        db_node.resources = refs

            seen.append(paper["arxiv_id"])
            seen_set.add(paper["arxiv_id"])
            src.seen_external_ids = seen[-200:]
            src.total_papers_imported += 1
            src.total_concepts_added += len(added_nodes)
            total_nodes_added += len(added_nodes)
            total_edges_added += len(added_edges)
            remaining_budget -= 1
            papers_processed.append(
                {
                    "source_id": src.id,
                    "arxiv_id": paper["arxiv_id"],
                    "title": paper["title"],
                    "url": paper["url"],
                    "concepts_added": [n.get("id") for n in added_nodes],
                }
            )
        db.commit()

    return {
        "provider_used": provider_used,
        "nodes_added": total_nodes_added,
        "edges_added": total_edges_added,
        "papers_processed": papers_processed,
    }


def _heuristic_discover_connections(
    g: nx.DiGraph,
    node_map: dict[str, ConceptNode],
    max_edges: int = 5,
) -> list[dict[str, str]]:
    """
    Zero-cost deterministic connection discovery:
    Finds explicit [[source-id|...]] mentions or strong lexical matches inside a
    concept's learning_material / summary where a direct 1-step prerequisite edge
    does not yet exist (not even transitively!) and cannot create a cycle.
    """
    sim_g = g.copy()
    discovered: list[dict[str, str]] = []

    # Prioritize under-connected Lv.3-5 concepts first
    targets = sorted(
        node_map.values(),
        key=lambda n: (g.in_degree(n.id), -n.difficulty, n.id),
    )

    wiki_link_re = re.compile(r"\[\[([a-z0-9\-]+)(?:\|[^\]]+)?\]\]")
    for tgt in targets:
        if len(discovered) >= max_edges:
            break
        if tgt.difficulty <= 1:
            continue

        text = f"{tgt.summary} {tgt.learning_material or ''}"
        mentioned_ids = wiki_link_re.findall(text)

        # Candidate sources: explicit wiki-link mentions first, then keyword overlap
        candidate_ids: list[str] = []
        for mid in mentioned_ids:
            if mid in node_map and mid != tgt.id and mid not in candidate_ids:
                candidate_ids.append(mid)

        for src_id in candidate_ids:
            if len(discovered) >= max_edges:
                break
            src = node_map[src_id]
            gap = tgt.difficulty - src.difficulty
            if gap < 0 or gap > 1:
                continue
            if sim_g.has_edge(src_id, tgt.id):
                continue
            if nx.has_path(sim_g, src_id, tgt.id):
                continue
            if would_create_cycle(sim_g, src_id, tgt.id):
                continue

            sim_g.add_edge(src_id, tgt.id)
            discovered.append(
                {
                    "source_id": src_id,
                    "target_id": tgt.id,
                    "strength": "recommended",
                    "rationale": f"{tgt.title} directly builds on {src.title} (discovered from article cross-references).",
                }
            )
    return discovered


async def _run_connection_discovery_step(
    db: Session,
    max_items: int = 5,
    provider: str | None = None,
    api_key: str | None = None,
) -> dict[str, Any]:
    """
    Discover missing valid 1-step prerequisite connections across existing nodes.
    Strictly enforces: gap in [0, 1], acyclic, and non-redundant (no existing path).
    """
    g, node_map, _ = load_graph_from_db(db)
    status = get_provider_status()
    req_prov = (provider or "").lower().strip()
    if req_prov == "heuristic":
        active_prov = "heuristic"
    elif api_key and req_prov in ("gemini", "openai", "anthropic"):
        active_prov = req_prov
    elif req_prov in status["configured_providers"]:
        active_prov = req_prov
    else:
        active_prov = status["active_provider"]

    proposed: list[dict[str, str]] = []
    provider_used = "heuristic:connection-scanner"

    if active_prov in ("gemini", "openai", "anthropic"):
        underconnected = [
            n for nid, n in node_map.items() if n.difficulty >= 3 and g.in_degree(nid) < 2
        ]
        underconnected.sort(key=lambda n: (g.in_degree(n.id), -n.difficulty, n.id))
        focus = underconnected[:8]
        if focus:
            focus_lines = "\n".join(
                f"- {n.id} (Lv.{n.difficulty}, {n.domain}, current_prereqs={list(g.predecessors(n.id))}): {n.title} — {n.summary}"
                for n in focus
            )
            catalog_lines = "\n".join(
                f"- {n.id} (Lv.{n.difficulty}, {n.domain}): {n.title}"
                for n in sorted(node_map.values(), key=lambda x: (x.difficulty, x.id))
            )
            system_prompt = (
                "You audit an academic knowledge DAG to discover missing 1-step prerequisite connections.\n"
                f"{DAG_RULES_PROMPT_BLOCK}\n"
                "Rules:\n"
                "- Only propose edges (source_id -> target_id) between EXISTING node IDs.\n"
                "- Strictly 0 <= difficulty(target) - difficulty(source) <= 1.\n"
                "- Never create cycles or redundant shortcuts already implied by existing paths.\n"
                'Return ONLY JSON: {"edges": [{"source_id": "...", "target_id": "...", "strength": "required|recommended", "rationale": "..."}]}.'
            )
            user_prompt = f"UNDER-CONNECTED CONCEPTS:\n{focus_lines}\n\nALL EXISTING CONCEPTS:\n{catalog_lines}"
            try:
                provider_used, raw = await _call_llm_json(
                    system_prompt, user_prompt, active_prov, api_key_override=api_key
                )
                for e in raw.get("edges", []):
                    s = str(e.get("source_id", "")).strip()
                    t = str(e.get("target_id", "")).strip()
                    if s in node_map and t in node_map:
                        proposed.append(
                            {
                                "source_id": s,
                                "target_id": t,
                                "strength": "required" if e.get("strength") == "required" else "recommended",
                                "rationale": str(e.get("rationale") or f"1-step prerequisite link from {s} to {t}")[:280],
                            }
                        )
            except Exception as exc:
                logger.warning("LLM connection discovery failed, using heuristic scanner: %s", exc)
                proposed = _heuristic_discover_connections(g, node_map, max_edges=max_items)
    else:
        proposed = _heuristic_discover_connections(g, node_map, max_edges=max_items)

    # Strictly validate every proposed edge against all DAG invariants before committing
    sim_g = g.copy()
    committed_edges: list[dict[str, str]] = []
    for e in proposed:
        if len(committed_edges) >= max_items:
            break
        s, t = e["source_id"], e["target_id"]
        if s == t or s not in node_map or t not in node_map:
            continue
        gap = node_map[t].difficulty - node_map[s].difficulty
        if gap < 0 or gap > 1:
            continue
        if sim_g.has_edge(s, t) or nx.has_path(sim_g, s, t):
            continue
        if would_create_cycle(sim_g, s, t):
            continue

        sim_g.add_edge(s, t)
        db.add(
            ConceptEdge(
                source_id=s,
                target_id=t,
                strength=e["strength"],
                rationale=e["rationale"],
            )
        )
        committed_edges.append(e)

    if committed_edges:
        db.commit()

    return {
        "provider_used": provider_used,
        "edges_added": len(committed_edges),
        "discovered_edges": committed_edges,
    }


async def _run_article_enrichment_step(
    db: Session,
    max_items: int = 3,
    provider: str | None = None,
    api_key: str | None = None,
) -> dict[str, Any]:
    """Upgrade the thinnest concept articles so every topic page meets monograph quality."""
    g, node_map, _ = load_graph_from_db(db)
    thin_nodes = [n for n in node_map.values() if _is_thin_article(n)]
    thin_nodes.sort(key=lambda n: (len(n.learning_material or ""), -n.difficulty, n.id))
    batch = thin_nodes[:max_items]

    if not batch:
        return {"provider_used": "none", "nodes_enriched": 0, "enriched_ids": []}

    status = get_provider_status()
    req_prov = (provider or "").lower().strip()
    if req_prov == "heuristic":
        active_prov = "heuristic"
    elif api_key and req_prov in ("gemini", "openai", "anthropic"):
        active_prov = req_prov
    elif req_prov in status["configured_providers"]:
        active_prov = req_prov
    else:
        active_prov = status["active_provider"]

    enriched_ids: list[str] = []
    provider_used = "heuristic:monograph-expander"

    for node in batch:
        prereqs = [node_map[pid] for pid in g.predecessors(node.id) if pid in node_map]
        unlocks = [node_map[uid] for uid in g.successors(node.id) if uid in node_map]
        prereq_links = ", ".join(f"[[{p.id}|{p.title}]]" for p in prereqs) or "foundational definitions"
        unlock_links = ", ".join(f"[[{u.id}|{u.title}]]" for u in unlocks) or "frontier research applications"

        if active_prov in ("gemini", "openai", "anthropic"):
            system_prompt = (
                "You are writing a gold-standard academic encyclopedia article for DAGpedia.\n"
                f"{DAG_RULES_PROMPT_BLOCK}\n"
                "Return ONLY JSON: {\"learning_material\": \"...\", \"diagnostic_question\": \"...\"} "
                "with 4 rich sections (### Motivation & Problem Statement, ### Formal Definition & Core Mechanics, "
                "### Concrete Example & Intuition, ### Pitfalls, Assumptions & Edge Cases), LaTeX math, "
                "and inline [[concept-id|Label]] wiki links."
            )
            user_prompt = (
                f"Concept: {node.title} (id={node.id}, Lv.{node.difficulty}, {node.domain})\n"
                f"Summary: {node.summary}\n"
                f"Direct prerequisites: {prereq_links}\n"
                f"Direct unlocks: {unlock_links}\n"
                f"Existing material:\n{node.learning_material or '(empty)'}"
            )
            try:
                provider_used, raw = await _call_llm_json(
                    system_prompt, user_prompt, active_prov, api_key_override=api_key
                )
                mat = str(raw.get("learning_material") or "").strip()
                if len(mat) > len(node.learning_material or ""):
                    node.learning_material = mat
                    if raw.get("diagnostic_question"):
                        node.diagnostic_question = str(raw["diagnostic_question"]).strip()
                    enriched_ids.append(node.id)
                    continue
            except Exception as exc:
                logger.warning("LLM enrichment failed for %s: %s", node.id, exc)

        # Deterministic monograph upgrade preserving existing content
        existing = (node.learning_material or "").strip()
        node.learning_material = (
            f"### Motivation & Problem Statement\n"
            f"**{node.title}** addresses a central problem in {node.subdomain} ({node.domain}): "
            f"{node.summary} Building directly on {prereq_links}, it establishes the conceptual bridge "
            f"needed to unlock {unlock_links}.\n\n"
            f"### Formal Definition & Core Mechanics\n"
            f"{existing or node.summary}\n\n"
            f"A learner approaching **{node.title}** should verify fluency in {prereq_links}, paying careful "
            f"attention to the exact hypotheses, domain constraints, and structural invariants that connect "
            f"earlier definitions to this level (Lv.{node.difficulty}).\n\n"
            f"### Concrete Example & Intuition\n"
            f"To build intuition, instantiate **{node.title}** on the simplest non-trivial case where each "
            f"prerequisite ({prereq_links}) plays an observable role, and trace how the result prepares the "
            f"machinery required in {unlock_links}.\n\n"
            f"### Pitfalls, Assumptions & Edge Cases\n"
            f"- Skipping direct prerequisites ({prereq_links}) often hides why key hypotheses are necessary.\n"
            f"- Always check boundary regimes, normalization conventions, and scaling assumptions before applying {node.title}."
        )
        enriched_ids.append(node.id)

    if enriched_ids:
        db.commit()

    return {
        "provider_used": provider_used,
        "nodes_enriched": len(enriched_ids),
        "enriched_ids": enriched_ids,
    }


async def run_pipeline_task(
    db: Session,
    task_type: str = "full_cycle",
    trigger: str = "manual",
    max_items: int = 3,
    source_ids: list[str] | None = None,
    provider: str | None = None,
    api_key: str | None = None,
    prefetched_papers_by_source: dict[str, list[dict[str, Any]]] | None = None,
) -> PipelineRunOut:
    """Execute an ongoing pipeline maintenance task and persist a PipelineRun audit record."""
    seed_default_pipeline_sources(db)
    run = PipelineRun(
        task_type=task_type,
        trigger=trigger,
        status="running",
        provider_used=provider or "auto",
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    nodes_added = 0
    edges_added = 0
    nodes_enriched = 0
    details: dict[str, Any] = {}
    providers_used: list[str] = []

    try:
        if task_type in ("arxiv_sync", "full_cycle"):
            sync_res = await _run_arxiv_sync_step(
                db=db,
                max_items=max_items,
                source_ids=source_ids,
                provider=provider,
                api_key=api_key,
                prefetched_papers_by_source=prefetched_papers_by_source,
            )
            nodes_added += sync_res["nodes_added"]
            edges_added += sync_res["edges_added"]
            details["arxiv_sync"] = sync_res
            providers_used.append(sync_res["provider_used"])

        if task_type in ("resolve_dependencies", "full_cycle"):
            res_out = await run_resolve_unsatisfied_job(
                db=db,
                batch_size=max_items,
                requested_provider=provider,
                api_key_override=api_key,
            )
            nodes_added += len(res_out.get("created_nodes", []))
            edges_added += len(res_out.get("created_edges", []))
            details["resolve_dependencies"] = {
                "newly_satisfied_ids": res_out.get("newly_satisfied_ids", []),
                "created_nodes_count": len(res_out.get("created_nodes", [])),
                "created_edges_count": len(res_out.get("created_edges", [])),
                "remaining_unsatisfied_count": res_out.get("remaining_unsatisfied_count", 0),
            }
            if res_out.get("provider_used") and res_out["provider_used"] != "none":
                providers_used.append(res_out["provider_used"])

        if task_type in ("discover_connections", "full_cycle"):
            conn_res = await _run_connection_discovery_step(
                db=db,
                max_items=max_items,
                provider=provider,
                api_key=api_key,
            )
            edges_added += conn_res["edges_added"]
            details["discover_connections"] = conn_res
            providers_used.append(conn_res["provider_used"])

        if task_type in ("enrich_articles", "full_cycle"):
            enr_res = await _run_article_enrichment_step(
                db=db,
                max_items=max_items,
                provider=provider,
                api_key=api_key,
            )
            nodes_enriched += enr_res["nodes_enriched"]
            details["enrich_articles"] = enr_res
            if enr_res["provider_used"] != "none":
                providers_used.append(enr_res["provider_used"])

        if task_type == "rebuild_clusters" or (
            task_type in ("arxiv_sync", "resolve_dependencies", "discover_connections", "full_cycle")
            and (nodes_added > 0 or edges_added > 0)
        ):
            use_llm_naming = provider != "heuristic" and get_provider_status()["active_provider"] != "heuristic"
            cl_res = await rebuild_clusters(
                db=db,
                use_llm=use_llm_naming,
                provider=provider,
                api_key=api_key,
            )
            details["clusters"] = {
                "areas_count": len(cl_res.clusters),
                "bundled_edges_count": len(cl_res.edges),
                "llm_named_count": cl_res.llm_named_count,
            }

        run.status = "completed"
        run.nodes_added = nodes_added
        run.edges_added = edges_added
        run.nodes_enriched = nodes_enriched
        run.provider_used = providers_used[0] if providers_used else "heuristic"
        run.details = details
        run.summary = (
            f"{task_type}: +{nodes_added} topics, +{edges_added} connections, "
            f"{nodes_enriched} articles enriched."
        )
        run.finished_at = utcnow()
        db.commit()
        db.refresh(run)
        return serialize_run(run)
    except Exception as exc:
        logger.exception("Pipeline task %s failed", task_type)
        run.status = "failed"
        run.error_message = str(exc)[:500]
        run.summary = f"{task_type} failed: {str(exc)[:180]}"
        run.finished_at = utcnow()
        db.commit()
        db.refresh(run)
        return serialize_run(run)


async def background_pipeline_loop(interval_minutes: int) -> None:
    """Optional recurring in-process loop when PIPELINE_AUTO_ENABLED=true."""
    interval_sec = max(60, interval_minutes * 60)
    logger.info("Ongoing knowledge pipeline scheduler started (every %d min)", interval_minutes)
    while True:
        await asyncio.sleep(interval_sec)
        db = SessionLocal()
        try:
            await run_pipeline_task(db, task_type="full_cycle", trigger="scheduled", max_items=3)
        except Exception as exc:
            logger.warning("Scheduled pipeline tick error: %s", exc)
        finally:
            db.close()
