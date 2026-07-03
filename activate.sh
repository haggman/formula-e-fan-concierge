#!/usr/bin/env bash
# Activate the formula-e-race-engineer dev environment.
#
# Usage (must use 'source', not bash):
#     source activate.sh
#
# Idempotent: safe to source multiple times per shell session.

# --- Region ---
# Default to us-central1 (matches gs://class-demo bucket region).
# Override before sourcing if your lab assigns a different region:
#     export REGION=us-east1
#     source activate.sh
export REGION="${REGION:-us-central1}"

# --- Project ID ---
# Read from gcloud config (Qwiklabs sets this).
export PROJECT_ID="${PROJECT_ID:-$(gcloud config get-value project 2>/dev/null)}"
if [[ -z "$PROJECT_ID" ]]; then
    echo "ERROR: no project set. Run 'gcloud config set project YOUR_PROJECT'." >&2
    return 1 2>/dev/null || exit 1
fi

# --- Virtual environment ---
# Find the repo root (the directory containing this script's parent).
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${REPO_ROOT}/.venv"

if [[ ! -d "$VENV_DIR" ]]; then
    echo ">>> Creating virtual environment at $VENV_DIR"
    python3 -m venv "$VENV_DIR"
fi

# shellcheck disable=SC1091
source "${VENV_DIR}/bin/activate"

# --- Install / update requirements ---
# Check if requirements are satisfied. If not, install.
# We use a stamp file so we don't run pip on every source.
REQ_FILE="${REPO_ROOT}/requirements.txt"
STAMP_FILE="${VENV_DIR}/.req-stamp"

if [[ -f "$REQ_FILE" ]]; then
    if [[ ! -f "$STAMP_FILE" ]] || [[ "$REQ_FILE" -nt "$STAMP_FILE" ]]; then
        echo ">>> Installing requirements (requirements.txt is newer than venv stamp)"
        echo "    upgrading pip, wheel, setuptools..."
        pip install --upgrade pip wheel setuptools 2>&1 | grep -E "^(Collecting|Installing|Successfully|Requirement already)" || true
        echo ""
        echo "    installing project requirements..."
        pip install -r "$REQ_FILE" 2>&1 | grep -E "^(Collecting|Installing|Successfully|Requirement already|ERROR)" || true
        touch "$STAMP_FILE"
        echo ""
        echo "    installing project packages (editable)..."
        pip install -e "$REPO_ROOT" 2>&1 | grep -E "^(Obtaining|Installing|Successfully|ERROR)" || true
    fi
fi

# --- Vertex AI / ADK ---
export GOOGLE_GENAI_USE_VERTEXAI=1
export GOOGLE_CLOUD_PROJECT="$PROJECT_ID"
export GOOGLE_CLOUD_LOCATION="${GOOGLE_CLOUD_LOCATION:-global}"

# --- Credential preflight (Application Default Credentials) ---
# The Python clients (Firestore, Vertex) authenticate via ADC, NOT the gcloud CLI
# login. In lab projects ADC can go stale, and then EVERY Firestore read HANGS
# silently — verify.sh check 2, scripts/test_frame_tools.py, and
# scripts/local_commentator.py all just sit there with no output and no error.
# Catch it here with a bounded check and name the exact fix, rather than letting it
# hang later. Non-fatal (this file is sourced — never exit the user's shell).
if ! timeout 8 gcloud auth application-default print-access-token >/dev/null 2>&1; then
    echo ""
    echo "  ⚠️  Application Default Credentials look stale or unavailable."
    echo "      Python clients (Firestore/Vertex) will HANG on reads until you fix this."
    echo "      Run:  gcloud auth application-default login"
    echo "      then: source activate.sh"
    echo ""
fi

# --- MCP Toolbox URL (auto-discovered from Cloud Run; bounded by timeout so
# a fresh project's first gcloud call can't silently hang the activation) ---
if [[ -z "${TOOLBOX_URL:-}" ]]; then
    echo ">>> Discovering TOOLBOX_URL (quick no-op if fe-toolbox isn't deployed yet)..."
    TOOLBOX_URL="$(timeout 10 gcloud run services describe fe-toolbox --region "$REGION" --format='value(status.url)' 2>/dev/null || true)"
fi
export TOOLBOX_URL

# --- Race-data subagent URL (auto-discovered; same pattern as TOOLBOX_URL). This
# is the BASE Cloud Run URL of the race-data-subagent — paste it as SERVICE_URL in
# the CX OpenAPI tool schema (solution/race_data_subagent/openapi_ask_race_data.yaml).
# No-op until setup/7_deploy_subagent.sh has run. Override the service name with
# SUBAGENT_SERVICE if you deployed under a different name. ---
SUBAGENT_SERVICE="${SUBAGENT_SERVICE:-race-data-subagent}"
if [[ -z "${SUBAGENT_URL:-}" ]]; then
    echo ">>> Discovering SUBAGENT_URL (quick no-op if ${SUBAGENT_SERVICE} isn't deployed yet)..."
    SUBAGENT_URL="$(timeout 10 gcloud run services describe "$SUBAGENT_SERVICE" --region "$REGION" --format='value(status.url)' 2>/dev/null || true)"
fi
export SUBAGENT_URL

# --- Agent mode (chunk 13) ---
# local  = InMemoryRunner in-process (the dev path, default)
# engine = the deployed Agent Engine (set AGENT_MODE=engine before sourcing,
#          or per-run: AGENT_MODE=engine uvicorn frontend.main:app ...)
export AGENT_MODE="${AGENT_MODE:-local}"

# --- Agent package (the starter/solution seam) ---
# Which package the frontend and dev scripts load the live commentator from:
#   starter.commentator  = the student build (DEFAULT — you work here)
#   solution.commentator = the complete reference (the answer key)
# Instructors / demoing the reference:
#   export AGENT_PACKAGE=solution.commentator   (before sourcing, or per-run)
export AGENT_PACKAGE="${AGENT_PACKAGE:-starter.commentator}"

# Engine resource name — auto-loaded from the deploy script's record.
ENGINE_RESOURCE_FILE="${REPO_ROOT}/deploy/.engine_resource"
if [[ -z "${AGENT_ENGINE_RESOURCE:-}" && -f "$ENGINE_RESOURCE_FILE" ]]; then
    export AGENT_ENGINE_RESOURCE="$(tr -d '[:space:]' < "$ENGINE_RESOURCE_FILE")"
fi

# --- Status ---
echo ""
echo "=================================================================="
echo "  formula-e-fan-concierge activated"
echo "=================================================================="
echo "  Project:    $PROJECT_ID"
echo "  Region:     $REGION"
echo "  Venv:       $VENV_DIR"
echo "  Python:     $(python3 --version)"
echo "  Agent mode: $AGENT_MODE"
echo "  Agent pkg:  $AGENT_PACKAGE"
echo "  Toolbox:    ${TOOLBOX_URL:-(none — run setup/all.sh)}"
echo "  Subagent:   ${SUBAGENT_URL:-(none — run setup/7_deploy_subagent.sh)}"
if [[ -n "${AGENT_ENGINE_RESOURCE:-}" ]]; then
    echo "  Engine:     $AGENT_ENGINE_RESOURCE"
else
    echo "  Engine:     (none — deploy/deploy_agent_engine.sh records one)"
fi
echo "=================================================================="
echo ""
echo "To deactivate: 'deactivate'"
echo "To re-install requirements: 'rm ${STAMP_FILE} && source activate.sh'"
