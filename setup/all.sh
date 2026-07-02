#!/usr/bin/env bash
# setup/all.sh — the one-command backend setup: steps 1-7, then verify.
# WHERE: Cloud Shell, repo root, after `source activate.sh`
# WHAT:  bash setup/all.sh
#
# Wall clock: budget 20-25 minutes, ~12 typical on a fresh project (Firestore
# index builds are the one variable). Idempotent: safe to rerun after a
# failure — completed steps fast-forward.
#
# This stands up the FULL backend the lab needs: the data plane (steps 1-6) AND
# the given race-data subagent in LLM mode (step 7). Students build the two voices
# on top of this; the concierge calls the subagent, so it must be running.
# The Agent-Engine + frontend "push to cloud" extras remain a later lab:
# setup/8_deploy_cloud.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
source setup/_lib.sh
require_activation venv

T0=$SECONDS
# Step 7 (the given subagent) deploys in LLM mode so the concierge gets real
# answers, not the deterministic wire-test stub. Honor an explicit override.
export DETERMINISTIC="${DETERMINISTIC:-0}"
STEPS=(1_enable_apis 2_load_bigquery 3_deploy_toolbox
       4_setup_firestore 5_deploy_state_writer 6_deploy_simulator
       7_deploy_subagent)

for step in "${STEPS[@]}"; do
    s0=$SECONDS
    bash "setup/${step}.sh"
    echo ""
    echo ">>> ${step} completed in $(( SECONDS - s0 ))s"
done

bash setup/verify.sh

echo ""
echo "=================================================================="
printf "  setup/all.sh complete in %dm %02ds\n" $(( (SECONDS - T0) / 60 )) $(( (SECONDS - T0) % 60 ))
echo "  Next: source activate.sh    (picks up TOOLBOX_URL + SUBAGENT_URL in this shell)"
echo "        then start building — see STUDENT_GUIDE.md"
echo "=================================================================="
