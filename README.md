# DAGpedia — The Universal Academic Knowledge DAG

An encyclopedia-style web application for learning any academic subject — from High School Math to Frontier Research — structured as a Directed Acyclic Graph (DAG) of atomic single-topic concepts.

## Core Features
- **Interactive Academic DAG**: Crisp black-on-white paper aesthetic with 97+ atomic single-topic nodes from High School Math through 2024–2026 Frontier Research.
- **Wikipedia-Style Concept Pages (`/concept/:id`)**: Classic serif article header, right-hand Infobox, boxed Contents TOC, Dependencies table (Prerequisites & Unlocks with rationales), categorized References (Wikis, Textbooks, Papers), KaTeX-rendered Learning Material with inline wiki hyperlinks to earlier topics, and on-demand **Expand Lesson with AI**.
- **Frontier-to-Target Path Tracing**: Click any node (or search) to trace the minimal prerequisite path from your current knowledge frontier (`Known` / `Familiar` / `Unknown`), with live `X / Total` progress fraction and Adaptive Frontier Assessment.
- **2-Phase PDF Manuscript Ingestion & Dependency Cleanup Job**: Upload a PDF manuscript or add a keyword → Stage 1 extracts atomic concepts as `unsatisfied` → Stage 2 **Cleanup Job** resolves 1-step prerequisites (`Δdifficulty ≤ 1`, zero duplicates) layer-by-layer until satisfied. See [GRAPH_RULES.md](GRAPH_RULES.md).

## Hosting on Google Cloud Run (`dagpedia`)

### 1. Deploy Unified App to Cloud Run
A unified multi-stage [Dockerfile](Dockerfile) builds the React frontend and serves both the SPA and FastAPI `/api/*` from a single Cloud Run service:

```bash
chmod +x deploy_cloudrun.sh
PROJECT_ID=your-gcp-project \
REGION=us-central1 \
DATABASE_URL="postgresql+psycopg://user:pass@host:5432/dagpedia" \
./deploy_cloudrun.sh
```
*(Leave `DATABASE_URL` empty for a quick ephemeral demo; use Neon, Supabase, or Cloud SQL PostgreSQL for durable production persistence.)*

### 2. Map Custom Domain (`dagpedia.com` / `dagpedia.org`)
```bash
gcloud beta run domain-mappings create \
  --project your-gcp-project \
  --region us-central1 \
  --service dagpedia \
  --domain dagpedia.org
```
Then add the DNS records printed by Cloud Run (`A`/`AAAA` for apex or `CNAME` → `ghs.googlehosted.com` for `www`) at your domain registrar. Cloud Run automatically provisions TLS/HTTPS certificates.

## Local Development
```bash
# Backend
cd backend && cp .env.example .env && uv sync --extra dev
uv run uvicorn app.main:app --reload --port 8001

# Frontend
cd frontend && npm install && VITE_API_PROXY_TARGET=http://localhost:8001 npm run dev
```
