#!/usr/bin/env bash
# race_reset_for_test.sh — put the replay at a lively mid-race moment so your
# commentator actually has something to call while you test. Rewinds to 15:00 into
# the race and runs it forward at 2x. Run it right before each challenge's test so
# every test sees the same kind of action.
#
#   bash scripts/race_reset_for_test.sh                  # 15:00 (900s) at 2x
#   AT=600 SPEED=3 bash scripts/race_reset_for_test.sh   # custom moment / speed
#
# Requires: `source activate.sh` in this tab (sets REGION) and a completed setup
# (fe-simulator deployed). The simulator is public, so no auth token is needed.
set -euo pipefail
: "${REGION:?run 'source activate.sh' first, then rerun this}"

AT="${AT:-900}"        # 900s = 15 minutes into the race
SPEED="${SPEED:-2}"

SIM_URL="${SIM_URL:-$(gcloud run services describe fe-simulator \
    --region "${REGION}" --format='value(status.url)' 2>/dev/null || true)}"
if [[ -z "${SIM_URL}" ]]; then
    echo "ERROR: fe-simulator not found in ${REGION}. Is setup complete?" >&2
    exit 1
fi

echo ">>> Rewinding the race to ${AT}s and running forward at ${SPEED}x ..."
# Restart FIRST: the publisher only re-emits frames when the target time is ahead
# of what it last sent, so a plain backward jump wouldn't refresh Firestore. A
# restart resets that marker; the jump then replays up to the target and onward.
curl -fsS -X POST "${SIM_URL}/restart" >/dev/null
curl -fsS -X POST "${SIM_URL}/speed"  -H 'Content-Type: application/json' -d "{\"multiplier\": ${SPEED}}" >/dev/null
curl -fsS -X POST "${SIM_URL}/jump"   -H 'Content-Type: application/json' -d "{\"race_time_s\": ${AT}}" >/dev/null
curl -fsS -X POST "${SIM_URL}/resume" >/dev/null || true

sleep 2
echo ">>> Simulator status now:"
curl -fsS "${SIM_URL}/status" 2>/dev/null | sed 's/^/    /' || true
echo ""
echo "Give it a couple of seconds to fill Firestore, then run your test."
