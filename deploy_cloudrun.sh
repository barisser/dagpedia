#!/usr/bin/env bash
set -euo pipefail

# One-command Google Cloud Run deployment for DAGpedia
# Usage:
#   PROJECT_ID=your-gcp-project REGION=us-central1 DATABASE_URL=postgresql://... ./deploy_cloudrun.sh

PROJECT_ID="${PROJECT_ID:-}"
REGION="${REGION:-us-central1}"
SERVICE_NAME="${SERVICE_NAME:-dagpedia}"
DATABASE_URL="${DATABASE_URL:-}"
GEMINI_MODEL="${GEMINI_MODEL:-gemini-4-hydrogen}"
GEMINI_THINKING_LEVEL="${GEMINI_THINKING_LEVEL:-MEDIUM}"

if [[ -z "$PROJECT_ID" ]]; then
  echo "Error: Set PROJECT_ID=<your-gcp-project-id>"
  exit 1
fi

# Optionally read GEMINI_API_KEY from env or local gitignored backend/.env
if [[ -z "${GEMINI_API_KEY:-}" && -f backend/.env ]]; then
  GEMINI_API_KEY="$(grep -E '^GEMINI_API_KEY=' backend/.env | cut -d= -f2- || true)"
fi

ENV_VARS="GEMINI_MODEL=${GEMINI_MODEL},GEMINI_THINKING_LEVEL=${GEMINI_THINKING_LEVEL},AI_PROVIDER=auto"
if [[ -n "${GEMINI_API_KEY:-}" ]]; then
  ENV_VARS="${ENV_VARS},GEMINI_API_KEY=${GEMINI_API_KEY}"
fi
if [[ -n "${DATABASE_URL}" ]]; then
  ENV_VARS="${ENV_VARS},DATABASE_URL=${DATABASE_URL}"
fi

echo "Deploying ${SERVICE_NAME} to Google Cloud Run (project=${PROJECT_ID}, region=${REGION})..."
gcloud run deploy "${SERVICE_NAME}" \
  --project "${PROJECT_ID}" \
  --region "${REGION}" \
  --source . \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --timeout 300 \
  --set-env-vars "${ENV_VARS}"

echo ""
echo "Done! To map your custom domain (e.g. dagpedia.org or www.dagpedia.org):"
echo "  gcloud beta run domain-mappings create --project ${PROJECT_ID} --region ${REGION} --service ${SERVICE_NAME} --domain dagpedia.org"
