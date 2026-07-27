# Race-Data Subagent — STARTER

> # ⛔ NOT part of this event — do not build this.
>
> **This is not one of your challenges.** The race-data subagent is **given**:
> `setup/all.sh` already deployed the finished version (from `solution/`) into your
> project, and the only thing you ever do with it is paste its URL
> (`echo $SUBAGENT_URL`) into a CX tool in **Challenge 5, step 3**.
>
> Your build today is **two files** — `starter/commentator/prompts.py` and
> `starter/commentator/agent.py` — plus the no-code concierge in CX Agent Studio.
> That's it. See `STUDENT_GUIDE.md`.
>
> The rest of this file describes the subagent as a **standalone exercise** for
> anyone who wants to come back and build it later. The stubs are real
> (`TODO(student)` markers in every file), so it works as a take-home. It is not
> on today's clock, and nothing in the event depends on you touching it.

---

## The exercise, if you want it later

Build the ADK agent that owns Firestore **"now"** + BigQuery **"then"** (Berlin
R10 + 10-season career), **time-honest**, served to CX on Cloud Run as a single
`POST /ask_race_data` OpenAPI operation. The agent IS the service — there is no
separate wrapper. Reference implementation: `solution/race_data_subagent/`.

### What you'd build vs what's given

**You build (the agent):**

- `tools/now_tools.py` — `get_field_now`, `get_car_now`, `get_recent_events`
  (field-wide Firestore reads, any car), plus `read_now` + `is_future_question`.
  Each "now" result carries `race_wall_time_ns`.
- `prompts.py` — the time-honesty doctrine + "now" vs "then" tool-choice rules.
- `config.py` — `RACE_START_EPOCH_NS` + `race_time_to_wall_ns` (the clock bridge;
  must match the commentator).
- `agent.py` — `root_agent`: now_tools + `ToolboxToolset` (the 14 BigQuery tools) +
  the prompt.

**Given (don't rebuild):** `app.py` (the FastAPI/`get_fast_api_app` service +
`POST /ask_race_data`), `requirements.txt`, `openapi_ask_race_data.yaml` (the CX
schema), and the shared `Dockerfile`/`cloudbuild.yaml` + deploy script in
`deploy/`. Note that `Dockerfile`, `cloudbuild.yaml` and `requirements.txt` live in
`solution/race_data_subagent/` — the deploy script reads them from there for either
package.

### Time-honesty (the whole point)

On every question: read a "now" tool first → take its `race_wall_time_ns` → pass
it as `through_time_ns` to **every** BigQuery call → never reveal anything after
the current moment. Derive `race_wall_time_ns` only from `race_time_s` (the clock
bridge), never from the real wall clock.

This is the rule that makes the concierge refuse "who wins?" — so if you do build
it, that refusal in Challenge 5 becomes *your* code talking.

### Run / deploy

First-light with no model/creds (proves the wire + the future refusal):

```bash
DETERMINISTIC=1 uvicorn app:app --port 8080   # from this folder, after read_now() exists
```

Deploy your build to Cloud Run (data layer up first — `bash setup/all.sh`):

```bash
SUBAGENT_PACKAGE=starter.race_data_subagent bash setup/7_deploy_subagent.sh
```

Then point a CX OpenAPI tool at it exactly as `STUDENT_GUIDE.md` Challenge 5 step 3
describes — same schema, same **Service agent ID token** auth, just your
`$SUBAGENT_URL` instead of the given one.
