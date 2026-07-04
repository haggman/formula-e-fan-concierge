#!/usr/bin/env bash
# Step 8 (OPTIONAL) — put the companion page on a public Cloud Run URL.
# WHERE: Cloud Shell, repo root, after `source activate.sh` AND setup/all.sh
# WHAT:  bash setup/8_deploy_cloud.sh
#        DEPLOY_AGENT_PACKAGE=starter.commentator bash setup/8_deploy_cloud.sh
#
# This is OPTIONAL. The full product already runs locally (bash demo.sh + Web
# Preview) against the data plane from setup/all.sh. This step exists only to put
# the companion page on a real public URL — e.g. for the opening demo.
#
# It deploys in LOCAL mode: the commentator runs IN-PROCESS in the container (no
# Agent Engine). All the detail — the load-bearing --min-instances=1 /
# --no-cpu-throttling settings, the IAM grants, the local-mode env — lives in
# deploy/deploy_frontend.sh; this is just a friendly wrapper for it.
#
# (The old Challenge-2 path here also deployed the agent to Vertex AI Agent Engine
# via deploy/deploy_agent_engine.sh and ran the frontend in engine mode. This lab
# doesn't use Agent Engine — the UI runs the agent itself — so that step is gone.)
set -euo pipefail
cd "$(dirname "$0")/.."
source setup/_lib.sh
require_activation venv

banner "Optional — deploy the companion page to Cloud Run (local mode)"
bash deploy/deploy_frontend.sh

echo ""
echo "Done. Open the printed URL — that's your public companion page."
