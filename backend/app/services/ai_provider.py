import json
import re
from typing import Any

import httpx

from app.config import get_settings
from app.services.graph_engine import slugify


SYSTEM_PROMPT = """You are an academic curriculum architect building a universal Directed Acyclic Graph (DAG) of human knowledge.
Given an input (a research topic, paper abstract, textbook syllabus, or raw notes) and a list of existing anchor concept IDs in the graph, extract a clean, well-structured set of academic concepts and prerequisite edges.

Rules:
1. Return ONLY valid JSON matching this exact schema:
{
  "nodes": [
    {
      "id": "kebab-case-slug",
      "title": "Human Readable Title",
      "domain": "Mathematics | Computer Science | Machine Learning | Physics | Biology | Economics | Frontier Research",
      "subdomain": "Specific subfield",
      "summary": "1-2 concise technical sentences",
      "difficulty": 1-5,
      "estimated_hours": 1.0-12.0,
      "is_frontier": true/false,
      "keywords": ["kw1", "kw2", "kw3"],
      "resources": [{"title": "Wikipedia / Paper", "url": "https://...", "kind": "wiki | paper | textbook | lecture"}],
      "learning_material": "Detailed markdown explanation assuming the reader understands all prerequisite nodes: bridge from prerequisites, formal mechanics/equations, key intuition, and common pitfalls.",
      "diagnostic_question": "One sharp conceptual question to test mastery"
    }
  ],
  "edges": [
    {
      "source_id": "prerequisite-node-id",
      "target_id": "dependent-node-id",
      "strength": "required | recommended",
      "rationale": "Brief reason why source is prerequisite for target"
    }
  ]
}
2. STRICT DAG INVARIANT: source_id -> target_id means source_id must be learned BEFORE target_id. Never create cycles.
3. Connect new concepts to existing anchor node IDs from the provided list whenever they are genuine prerequisites!
4. Keep IDs concise, canonical kebab-case slugs.
"""


def get_provider_status() -> dict[str, Any]:
    s = get_settings()
    configured: list[str] = []
    if s.gemini_api_key:
        configured.append("gemini")
    if s.openai_api_key:
        configured.append("openai")
    if s.anthropic_api_key:
        configured.append("anthropic")
    configured.append("heuristic")

    pref = s.ai_provider.lower().strip()
    if pref != "auto" and pref in configured:
        active = pref
    else:
        active = configured[0]

    return {
        "active_provider": active,
        "configured_providers": configured,
        "models": {
            "gemini": s.gemini_model,
            "openai": s.openai_model,
            "anthropic": s.anthropic_model,
            "heuristic": "built-in-dag-parser-v1",
        },
    }


def _extract_json_block(text: str) -> dict[str, Any]:
    text = text.strip()
    # Strip markdown code fences if present
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fenced:
        text = fenced.group(1)
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start : end + 1]
    return json.loads(text)


def _gemini_endpoint_url(model: str, api_key: str) -> str:
    """Google AI Studio Gemini endpoint (pass API key via x-goog-api-key header)."""
    return f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def _gemini_generation_config(temperature: float) -> dict[str, Any]:
    s = get_settings()
    cfg: dict[str, Any] = {
        "temperature": temperature,
        "responseMimeType": "application/json",
    }
    if s.gemini_thinking_level:
        cfg["thinkingConfig"] = {"thinkingLevel": s.gemini_thinking_level.upper()}
    return cfg


def _extract_gemini_text(data: dict[str, Any]) -> str:
    """Return the final non-thought text part from a Gemini generateContent response."""
    parts = data["candidates"][0]["content"].get("parts", [])
    non_thought = [p.get("text", "") for p in parts if not p.get("thought") and p.get("text")]
    if non_thought:
        return "\n".join(non_thought)
    return parts[-1].get("text", "") if parts else ""


async def _call_gemini(prompt: str, api_key: str, model: str) -> dict[str, Any]:
    url = _gemini_endpoint_url(model, api_key)
    headers = {"x-goog-api-key": api_key}
    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": _gemini_generation_config(0.2),
    }
    async with httpx.AsyncClient(timeout=150.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    raw_text = _extract_gemini_text(data)
    return _extract_json_block(raw_text)


async def _call_openai(prompt: str, api_key: str, model: str) -> dict[str, Any]:
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}"}
    payload = {
        "model": model,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    }
    async with httpx.AsyncClient(timeout=90.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    raw_text = data["choices"][0]["message"]["content"]
    return _extract_json_block(raw_text)


async def _call_anthropic(prompt: str, api_key: str, model: str) -> dict[str, Any]:
    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    payload = {
        "model": model,
        "max_tokens": 4096,
        "temperature": 0.2,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": prompt}],
    }
    async with httpx.AsyncClient(timeout=90.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    raw_text = data["content"][0]["text"]
    return _extract_json_block(raw_text)


def _heuristic_extract(
    mode: str,
    title: str,
    input_payload: str,
    existing_anchors: list[dict[str, str]],
    domain_hint: str | None,
    target_node_count: int,
) -> dict[str, Any]:
    """
    Deterministic offline/no-key extractor so bulk ingestion works immediately
    for demos, tests, syllabi outlines, and structured JSON imports.
    """
    domain = domain_hint or "Frontier Research"
    anchor_ids = {a["id"] for a in existing_anchors}

    if mode == "json":
        parsed = json.loads(input_payload)
        if isinstance(parsed, list):
            return {"nodes": parsed, "edges": []}
        return {
            "nodes": parsed.get("nodes", []),
            "edges": parsed.get("edges", []),
        }

    # Try to find an existing anchor that matches words in input_payload or title
    combined_lower = f"{title} {input_payload}".lower()
    matched_anchors: list[str] = []
    for a in existing_anchors:
        a_words = [w for w in re.split(r"[^a-z0-9]+", a["title"].lower()) if len(w) >= 4]
        if a["id"] in combined_lower or any(w in combined_lower for w in a_words):
            matched_anchors.append(a["id"])
    matched_anchors = matched_anchors[:2]

    if mode == "text":
        # Extract headings, bullet items, or numbered syllabus lines
        lines = [ln.strip() for ln in input_payload.splitlines() if ln.strip()]
        concepts: list[tuple[str, str]] = []
        for ln in lines:
            cleaned = re.sub(r"^(?:[-*•]+|\d+[.)]|#+)\s*", "", ln).strip()
            if len(cleaned) < 3:
                continue
            if ":" in cleaned:
                head, desc = cleaned.split(":", 1)
                head = head.strip()
                desc = desc.strip() or f"Core academic concept covering {head}."
            else:
                head = cleaned[:90]
                desc = f"Key concept extracted from '{title}': {cleaned}."
            concepts.append((head, desc))

        # Fallback to sentence splitting if it was a single paragraph
        if len(concepts) < 2:
            sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", input_payload) if len(s.strip()) > 15]
            for idx, s in enumerate(sentences[:target_node_count], start=1):
                head = " ".join(s.split()[:6]).rstrip(".,;:")
                concepts.append((head, s))

        concepts = concepts[:target_node_count]
    else:
        # Topic mode: synthesize a structured progressive curriculum DAG for any topic
        topic = input_payload.strip() or title.strip()
        base_stages = [
            (f"Foundations of {topic}", f"Core definitions, notation, and mathematical/conceptual primitives of {topic}.", 2, False),
            (f"Formal Models in {topic}", f"Primary theoretical frameworks, governing equations, and structural properties of {topic}.", 3, False),
            (f"Algorithms & Methods for {topic}", f"Computational algorithms, inference/optimization procedures, and practical implementations in {topic}.", 4, False),
            (f"Empirical Benchmarks & Analysis in {topic}", f"Evaluation methodology, failure modes, scaling behavior, and ablation analysis in {topic}.", 4, False),
            (f"Frontier Open Problems in {topic}", f"Current research frontier, recent breakthroughs, and open theoretical/engineering challenges in {topic}.", 5, True),
        ]
        nodes = []
        edges = []
        prev_id: str | None = None
        for idx, (ctitle, cdesc, diff, frontier) in enumerate(base_stages):
            cid = slugify(ctitle)
            nodes.append(
                {
                    "id": cid,
                    "title": ctitle,
                    "domain": domain,
                    "subdomain": topic[:80],
                    "summary": cdesc,
                    "difficulty": diff,
                    "estimated_hours": round(2.5 + idx * 1.0, 1),
                    "is_frontier": frontier,
                    "keywords": [w.lower() for w in re.findall(r"[A-Za-z0-9]{3,}", topic)[:5]] + [domain.lower()],
                    "diagnostic_question": f"Can you explain the central mechanism of {ctitle} and how it connects to prior concepts?",
                }
            )
            if idx == 0 and matched_anchors:
                for anc in matched_anchors:
                    edges.append(
                        {
                            "source_id": anc,
                            "target_id": cid,
                            "strength": "recommended",
                            "rationale": f"{anc} provides foundational background for {ctitle}",
                        }
                    )
            if prev_id:
                edges.append(
                    {
                        "source_id": prev_id,
                        "target_id": cid,
                        "strength": "required",
                        "rationale": f"Mastery of {prev_id} prepares for {cid}",
                    }
                )
            prev_id = cid
        return {"nodes": nodes, "edges": edges}

    nodes = []
    edges = []
    seen_ids: set[str] = set()
    prev_id = None
    for idx, (head, desc) in enumerate(concepts):
        cid = slugify(head)
        if cid in seen_ids:
            cid = f"{cid}-{idx + 1}"
        seen_ids.add(cid)
        diff = min(5, max(1, 1 + (idx * 4) // max(1, len(concepts) - 1)))
        nodes.append(
            {
                "id": cid,
                "title": head,
                "domain": domain,
                "subdomain": title[:80],
                "summary": desc,
                "difficulty": diff,
                "estimated_hours": 3.0,
                "is_frontier": diff >= 5,
                "keywords": [w.lower() for w in re.findall(r"[A-Za-z0-9]{4,}", head)[:5]],
                "diagnostic_question": f"Can you explain and apply {head} in practice?",
            }
        )
        if idx == 0:
            for anc in matched_anchors:
                if anc in anchor_ids and anc != cid:
                    edges.append(
                        {
                            "source_id": anc,
                            "target_id": cid,
                            "strength": "recommended",
                            "rationale": f"Links imported curriculum to existing concept {anc}",
                        }
                    )
        if prev_id and prev_id != cid:
            edges.append(
                {
                    "source_id": prev_id,
                    "target_id": cid,
                    "strength": "required",
                    "rationale": "Sequential prerequisite order from imported syllabus/text",
                }
            )
        prev_id = cid

    return {"nodes": nodes, "edges": edges}


BACKTRACK_SYSTEM_PROMPT = """You are an academic curriculum architect maintaining a universal Directed Acyclic Graph (DAG) of human knowledge.

The user wants to add ONE specific target concept (keyword) to the DAG, and you must BACKTRACK all missing prerequisite concepts needed to understand it, stopping as soon as every prerequisite branch connects to EXISTING anchor nodes already in the graph.

STRICT RULES:
1. ATOMIC GRANULARITY: Every node MUST be ONE single concept (like a single Wikipedia article title, e.g. "Kalman Gain", "State-Space Representation", "Bayesian Filtering"). NEVER bundle 2-3 unrelated topics into one node.
2. BACKTRACK TO ANCHORS: Inspect the provided list of existing DAG node IDs. Reuse existing node IDs as `source_id` in `edges` wherever they are genuine prerequisites! Only create NEW nodes for missing concepts between existing anchors and the target concept.
3. STRICT DAG INVARIANT: `source_id -> target_id` means `source_id` must be learned BEFORE `target_id`. Zero cycles.
4. COMPLETE ACADEMIC CONTENT: Every new node MUST include:
   - `id`: concise kebab-case slug
   - `title`: clean single-concept title
   - `domain`: e.g. "Mathematics", "Computer Science", "Machine Learning", "Physics", "Biology", "Economics", "Frontier Research"
   - `subdomain`: specific subfield
   - `summary`: 1-2 crisp encyclopedia sentences
   - `difficulty`: integer 1-5
   - `estimated_hours`: float 1.0-8.0
   - `is_frontier`: boolean
   - `keywords`: 3-6 lowercase keywords
   - `resources`: at least 1 Wikipedia link (`kind: "wiki"`) and 1 textbook/paper link (`kind: "textbook"` or `"paper"`)
   - `learning_material`: rich markdown with LaTeX math ($...$ / $$...$$) written ASSUMING mastery of its direct prerequisites
   - `diagnostic_question`: one sharp self-check question
5. Return ONLY valid JSON matching:
{
  "target_node_id": "kebab-case-slug-of-target",
  "nodes": [ ... ],
  "edges": [
    {
      "source_id": "prereq-id-existing-or-new",
      "target_id": "dependent-id-new",
      "strength": "required | recommended",
      "rationale": "Concise reason why source is needed for target"
    }
  ]
}
"""


def _heuristic_backtrack(
    keyword: str,
    existing_anchors: list[dict[str, str]],
    domain_hint: str | None,
    max_new_nodes: int,
) -> dict[str, Any]:
    """
    Smart offline/no-key backtracking generator:
    Matches the target keyword to the best existing anchor nodes in the live DAG
    and synthesizes a clean chain of atomic single-concept prerequisites leading
    up to the target concept.
    """
    topic = keyword.strip()
    target_id = slugify(topic)
    anchor_map = {a["id"]: a for a in existing_anchors}
    q_low = topic.lower()

    # Check if the concept already exists
    if target_id in anchor_map:
        return {"target_node_id": target_id, "nodes": [], "edges": []}

    # Domain + anchor routing heuristics so backtracked chains attach cleanly to real DAG nodes
    domain_rules: list[tuple[list[str], str, list[str], list[tuple[str, str, int]]]] = [
        (
            ["kalman", "filter", "slam", "control", "bayesian", "markov", "hmm", "particle"],
            "Mathematics",
            ["bayes-theorem", "gaussian-distribution", "matrices"],
            [
                ("Linear State-Space Models", "Discrete-time linear dynamical systems with noisy state transitions and observations.", 3),
                ("Recursive Bayesian Estimation", "Sequential predict-and-update belief propagation over hidden state distributions.", 4),
            ],
        ),
        (
            ["black-scholes", "option", "stochastic", "finance", "ito", "martingale", "pricing"],
            "Mathematics",
            ["sdes", "gaussian-distribution", "odes"],
            [
                ("Geometric Brownian Motion", "Continuous-time log-normal stochastic process modeling multiplicative asset dynamics.", 4),
                ("Risk-Neutral Valuation", "No-arbitrage pricing by changing probability measure so discounted prices are martingales.", 4),
            ],
        ),
        (
            ["attention", "transformer", "llm", "lora", "quantization", "moe", "kv", "decoding", "rope", "mamba"],
            "Frontier Research",
            ["scaled-dot-product-attention", "kv-caching", "svd"],
            [
                (f"Mathematical Formulation of {topic}", f"Core tensor equations, complexity bounds, and structural properties underlying {topic}.", 4),
            ],
        ),
        (
            ["diffusion", "flow", "gan", "score", "generative", "consistency", "rectified"],
            "Frontier Research",
            ["score-matching", "ddpm", "odes"],
            [
                (f"Probability Path in {topic}", f"Continuous-time transport and noise-to-data trajectory formulation used in {topic}.", 4),
            ],
        ),
        (
            ["quantum", "qubit", "anyon", "topological", "hamiltonian", "ising", "vqe", "qaoa"],
            "Physics",
            ["schrodinger-equation", "quantum-entanglement", "unitary-operators"],
            [
                (f"Quantum Formulation of {topic}", f"Hilbert-space operators, eigenstates, and circuit/physical realizations of {topic}.", 4),
            ],
        ),
        (
            ["zk", "snark", "stark", "crypto", "merkle", "signature", "lattice", "homomorphic", "fhe", "privacy"],
            "Computer Science",
            ["finite-fields", "dags-graph-algorithms", "propositional-logic-proofs"],
            [
                (f"Algebraic Reduction for {topic}", f"Translating computational statements into verifiable algebraic constraints for {topic}.", 4),
            ],
        ),
        (
            ["causal", "do-calculus", "counterfactual", "instrumental", "econometrics", "pearl"],
            "Mathematics",
            ["bayes-theorem", "dags-graph-algorithms", "expectation-variance"],
            [
                ("Structural Causal Models", "Formal directed acyclic models specifying functional mechanisms and interventions.", 3),
                ("d-Separation and Backdoor Criterion", "Graphical criteria identifying confounding paths and valid adjustment sets in causal DAGs.", 4),
            ],
        ),
        (
            ["category", "functor", "monad", "topology", "manifold", "riemannian", "galois", "group", "ring"],
            "Mathematics",
            ["propositional-logic-proofs", "functions", "eigenvalues"],
            [
                (f"Algebraic Preliminaries for {topic}", f"Core axioms, morphisms, and structural invariants required to define {topic}.", 3),
            ],
        ),
        (
            ["crispr", "protein", "alphafold", "dna", "rna", "genome", "biology", "neuroscience", "synapse"],
            "Biology",
            ["bayes-theorem", "backpropagation", "message-passing-gnns"],
            [
                (f"Molecular Foundations of {topic}", f"Biochemical structure, information flow, and mechanistic principles underlying {topic}.", 3),
            ],
        ),
    ]

    chosen_domain = domain_hint or "Frontier Research"
    chosen_anchors: list[str] = []
    intermediate_specs: list[tuple[str, str, int]] = []

    for triggers, dom, anchors, inters in domain_rules:
        if any(t in q_low for t in triggers):
            if not domain_hint:
                chosen_domain = dom
            chosen_anchors = [a for a in anchors if a in anchor_map]
            intermediate_specs = inters
            break

    # Also match any existing DAG node whose title words overlap with the keyword
    if not chosen_anchors:
        kw_tokens = {w for w in re.findall(r"[a-z0-9]{4,}", q_low)}
        for a in existing_anchors:
            a_tokens = {w for w in re.findall(r"[a-z0-9]{4,}", a["title"].lower())}
            if kw_tokens & a_tokens:
                chosen_anchors.append(a["id"])
        chosen_anchors = chosen_anchors[:2]

    # Universal fallback anchors if nothing matched
    if not chosen_anchors:
        for fallback in ("matrices", "bayes-theorem", "derivatives"):
            if fallback in anchor_map:
                chosen_anchors.append(fallback)
                if len(chosen_anchors) >= 2:
                    break

    if not intermediate_specs and max_new_nodes >= 2:
        intermediate_specs = [
            (
                f"Core Formalism of {topic}",
                f"Foundational definitions, governing equations, and mathematical primitives directly required to understand {topic}.",
                3,
            )
        ]

    # Respect max_new_nodes (reserve 1 slot for target)
    intermediate_specs = intermediate_specs[: max(0, max_new_nodes - 1)]

    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    wiki_slug = topic.replace(" ", "_")

    prev_ids = list(chosen_anchors)
    for title_i, summary_i, diff_i in intermediate_specs:
        cid = slugify(title_i)
        if cid in anchor_map:
            prev_ids = [cid]
            continue
        nodes.append(
            {
                "id": cid,
                "title": title_i,
                "domain": chosen_domain,
                "subdomain": topic[:80],
                "summary": summary_i,
                "difficulty": diff_i,
                "estimated_hours": 3.0,
                "is_frontier": False,
                "keywords": [w.lower() for w in re.findall(r"[A-Za-z0-9]{3,}", title_i)[:5]],
                "resources": [
                    {
                        "title": f"Wikipedia: {title_i}",
                        "url": f"https://en.wikipedia.org/wiki/Special:Search?search={title_i.replace(' ', '+')}",
                        "kind": "wiki",
                    }
                ],
                "learning_material": (
                    f"### Building on Prerequisites\n"
                    f"Assuming mastery of {', '.join(anchor_map[p]['title'] for p in prev_ids if p in anchor_map) or 'the foundational prerequisites'}, "
                    f"**{title_i}** establishes the direct conceptual bridge needed before studying **{topic}**.\n\n"
                    f"### Key Mechanism\n{summary_i}"
                ),
                "diagnostic_question": f"Can you state the core definition of {title_i} and explain how it prepares you for {topic}?",
            }
        )
        for pid in prev_ids:
            edges.append(
                {
                    "source_id": pid,
                    "target_id": cid,
                    "strength": "required",
                    "rationale": f"{anchor_map.get(pid, {}).get('title', pid)} provides the prerequisite basis for {title_i}",
                }
            )
        prev_ids = [cid]

    # Add the exact target node
    target_diff = min(5, max(3, (intermediate_specs[-1][2] + 1) if intermediate_specs else 4))
    nodes.append(
        {
            "id": target_id,
            "title": topic,
            "domain": chosen_domain,
            "subdomain": topic[:80],
            "summary": f"Academic concept covering the formal theory, mechanisms, and applications of {topic}.",
            "difficulty": target_diff,
            "estimated_hours": 4.0,
            "is_frontier": target_diff >= 5 or chosen_domain == "Frontier Research",
            "keywords": [w.lower() for w in re.findall(r"[A-Za-z0-9]{2,}", topic)[:6]],
            "resources": [
                {
                    "title": f"Wikipedia: {topic}",
                    "url": f"https://en.wikipedia.org/wiki/{wiki_slug}",
                    "kind": "wiki",
                },
                {
                    "title": f"arXiv Papers: {topic}",
                    "url": f"https://arxiv.org/search/?query={topic.replace(' ', '+')}&searchtype=all",
                    "kind": "paper",
                },
            ],
            "learning_material": (
                f"### Building on Prerequisites\n"
                f"**{topic}** synthesizes its direct prerequisites ({', '.join(p for p in prev_ids)}) into a unified framework.\n\n"
                f"### Overview & Formal Structure\n"
                f"To master **{topic}**, focus on how the underlying mathematical/algorithmic primitives compose, what assumptions guarantee correctness or convergence, and where the method outperforms simpler baselines.\n\n"
                f"*Tip: Configure `GEMINI_API_KEY`, `OPENAI_API_KEY`, or `ANTHROPIC_API_KEY` on the backend to have an LLM author full derivations, exact papers, and custom equations automatically.*"
            ),
            "diagnostic_question": f"Could you derive or explain the core mechanism of {topic} from its prerequisites without notes?",
        }
    )

    for pid in prev_ids:
        edges.append(
            {
                "source_id": pid,
                "target_id": target_id,
                "strength": "required",
                "rationale": f"Directly required to understand {topic}",
            }
        )

    return {"target_node_id": target_id, "nodes": nodes, "edges": edges}


async def backtrack_concept_dag(
    keyword: str,
    existing_anchors: list[dict[str, str]],
    domain_hint: str | None = None,
    max_new_nodes: int = 8,
    requested_provider: str | None = None,
    api_key_override: str | None = None,
) -> tuple[str, dict[str, Any]]:
    """
    Given a single target keyword, backtrack all atomic prerequisite concepts
    needed to understand it until every branch connects to existing DAG anchors.
    """
    settings = get_settings()
    status = get_provider_status()

    req_prov = (requested_provider or "").lower().strip()
    if api_key_override and req_prov in ("gemini", "openai", "anthropic"):
        provider = req_prov
    elif req_prov in status["configured_providers"]:
        provider = req_prov
    else:
        provider = status["active_provider"]

    gem_key = api_key_override if (provider == "gemini" and api_key_override) else settings.gemini_api_key
    oai_key = api_key_override if (provider == "openai" and api_key_override) else settings.openai_api_key
    ant_key = api_key_override if (provider == "anthropic" and api_key_override) else settings.anthropic_api_key

    anchor_list = "\n".join(f"- {a['id']}: {a['title']}" for a in existing_anchors[:150])
    user_prompt = (
        f"Target Concept Keyword: {keyword}\n"
        f"Domain Hint: {domain_hint or 'Auto-detect'}\n"
        f"Max New Atomic Nodes to Create (including target): {max_new_nodes}\n\n"
        f"EXISTING ANCHOR NODES IN THE DAG (reuse these IDs as source_id prerequisites!):\n"
        f"{anchor_list}\n\n"
        f"Backtrack from '{keyword}' to the existing anchor nodes above, creating only the missing atomic single-concept nodes needed to understand '{keyword}'."
    )

    if provider == "gemini" and gem_key:
        url = _gemini_endpoint_url(settings.gemini_model, gem_key)
        headers = {"x-goog-api-key": gem_key}
        payload = {
            "systemInstruction": {"parts": [{"text": BACKTRACK_SYSTEM_PROMPT}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": _gemini_generation_config(0.2),
        }
        async with httpx.AsyncClient(timeout=150.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            raw_text = _extract_gemini_text(resp.json())
        return f"gemini:{settings.gemini_model}", _extract_json_block(raw_text)

    if provider == "openai" and oai_key:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {oai_key}"}
        payload = {
            "model": settings.openai_model,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": BACKTRACK_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        }
        async with httpx.AsyncClient(timeout=90.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            raw_text = resp.json()["choices"][0]["message"]["content"]
        return f"openai:{settings.openai_model}", _extract_json_block(raw_text)

    if provider == "anthropic" and ant_key:
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": ant_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        payload = {
            "model": settings.anthropic_model,
            "max_tokens": 4096,
            "temperature": 0.2,
            "system": BACKTRACK_SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        async with httpx.AsyncClient(timeout=90.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            raw_text = resp.json()["content"][0]["text"]
        return f"anthropic:{settings.anthropic_model}", _extract_json_block(raw_text)

    data = _heuristic_backtrack(
        keyword=keyword,
        existing_anchors=existing_anchors,
        domain_hint=domain_hint,
        max_new_nodes=max_new_nodes,
    )
    return "heuristic:built-in-backtracker-v1", data


async def extract_knowledge_dag(
    mode: str,
    title: str,
    input_payload: str,
    existing_anchors: list[dict[str, str]],
    domain_hint: str | None = None,
    target_node_count: int = 12,
    requested_provider: str | None = None,
) -> tuple[str, dict[str, Any]]:
    """
    Dispatch bulk concept extraction to the configured AI provider
    (Gemini / OpenAI / Anthropic) or built-in heuristic parser.
    """
    settings = get_settings()
    status = get_provider_status()

    if mode == "json":
        return "json-parser", _heuristic_extract(
            mode, title, input_payload, existing_anchors, domain_hint, target_node_count
        )

    provider = (requested_provider or status["active_provider"]).lower().strip()
    if provider not in status["configured_providers"]:
        provider = status["active_provider"]

    anchor_preview = ", ".join(f"{a['id']} ({a['title']})" for a in existing_anchors[:80])
    user_prompt = (
        f"Mode: {mode}\n"
        f"Import Title: {title}\n"
        f"Domain Hint: {domain_hint or 'Auto-detect'}\n"
        f"Target Concept Count: ~{target_node_count} nodes\n"
        f"Existing Anchor Nodes in Graph: [{anchor_preview}]\n\n"
        f"INPUT CONTENT:\n{input_payload}"
    )

    if provider == "gemini" and settings.gemini_api_key:
        data = await _call_gemini(user_prompt, settings.gemini_api_key, settings.gemini_model)
        return f"gemini:{settings.gemini_model}", data
    if provider == "openai" and settings.openai_api_key:
        data = await _call_openai(user_prompt, settings.openai_api_key, settings.openai_model)
        return f"openai:{settings.openai_model}", data
    if provider == "anthropic" and settings.anthropic_api_key:
        data = await _call_anthropic(user_prompt, settings.anthropic_api_key, settings.anthropic_model)
        return f"anthropic:{settings.anthropic_model}", data

    data = _heuristic_extract(
        mode, title, input_payload, existing_anchors, domain_hint, target_node_count
    )
    return "heuristic:built-in-dag-parser-v1", data
