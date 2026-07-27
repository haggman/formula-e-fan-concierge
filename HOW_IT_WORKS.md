# How it works — the ten-minute orientation

Read this before you start building. It answers the questions the codebase
assumes you've already asked: what's replaying, what you build versus what's
given, why the commentator never goes quiet, and how a fan's question gets a
grounded answer. Python knowledge assumed; nothing else.

## The system in one paragraph

A recorded Formula E race — the **2024 Berlin E-Prix, Round 10** — replays
through your project as if it were live. A **simulator** publishes one JSON
*frame* per race-second to Pub/Sub; a **State Writer worker pool** turns each
frame into Firestore documents — that's the **"now."** The same race's full
timing history, plus ten seasons of driver and team careers, sit in **BigQuery**
behind an **MCP Toolbox** of query tools — that's the **"then."** A given
**race-data subagent** (ADK) owns both worlds and is *time-honest* — it never
looks past the replay's current moment. On top of all this sits a given **fan
companion UI**: a live track map, a running-order **gap strip**, and a scrolling
commentary feed. You build the **two voices** that bring it to life:

- **The Commentator** (ADK, you write it) — calls the race play-by-play and
  narrows onto whichever car a fan clicks.
- **The CX Concierge** (low-code, you build it in CX Agent Studio) — the chat
  bubble that answers anything a fan asks, grounded and spoiler-free.

Everything the two voices *depend on* — the data plane, the subagent, the
knowledge stores, the frontend — is stood up for you (the instructor stack).
You build the voices.

Here's the whole thing on one page — the same diagram that opens the Student
Guide, so you've already met it. Grey is given, amber is what you build. Every
piece named in the sections below appears here, so keep this picture handy as you
read:

![Architecture — the given stack and the two voices you build](docs/architecture.svg)

## What is a frame?

One snapshot of the entire race at one race-second (heavily trimmed):

```json
{
  "race_time_s": 193,
  "race_phase": "racing",
  "cars": [
    {"car_number": 13, "driver_short_name": "DAC", "position": 6,
     "current_lap": 3, "speed_kmh": 140.3,
     "gps": {"lat": 52.4811, "lng": 13.3910},
     "energy": {"pct_remaining": 93.05},
     "attack_mode": {"active": false, "activations_used": 0,
                     "scenario": 2, "remaining_budget_s": 240.0}},
    "... 21 more cars ..."
  ],
  "events": [{"type": "overtake", "car_number": 13, "...": "..."}]
}
```

The State Writer splits each frame in two: the whole frame overwrites **one**
Firestore doc, `race_states/berlin_2024_r10` (the current state of the world),
and each item in `events[]` becomes its own doc in `race_events/` (the queryable
recent past). Writes are idempotent (deterministic event IDs), so replays and
Pub/Sub redelivery converge instead of duplicating. Curl `$SIM_URL/schema` any
time to see a real, complete frame.

**So how much of the race is actually in Firestore?** Very little, and that's the
point. Firestore only ever holds **the current moment plus what's already
happened** — not the whole race. Concretely: *one* state document (a few KB — the
22 cars right now, overwritten every second, so it's always just "now"), and a
*growing* collection of event documents (the notable moments — overtakes, Attack
Mode, laps, race-control messages) that accrues as the replay plays **forward**.
Ask it "what's happening?" at race-second 200 and it knows seconds 0–200; it has
no idea what happens at second 600 yet, because that frame hasn't been published.
That's what makes the whole system *time-honest* at the source. The heavy history
— every lap, every energy curve, ten seasons of careers — lives in **BigQuery**,
not Firestore; Firestore stays small and live.

**Does restarting the simulator wipe Firestore?** No. A restart just resets the
sim's clock to the grid and re-publishes; the state doc gets overwritten and
events re-write to the **same deterministic IDs**, so the same race converges onto
the same docs instead of piling up duplicates. The only thing that truly empties
the store is running `python scripts/reset_race_state.py` (it deletes the state
doc and every event for the race). And if the simulator is still publishing while
you reset, Firestore just repopulates from the current moment a second later — a
clean replay, which is usually exactly what you want.

## Two voices, one race

Here's the screen the two voices share — the track map and running-order gap strip
on the left, the scrolling commentary feed the *commentator* fills, and the
*concierge* chat bubble bottom-right:

![The Race-Day Companion screen — track map, gap strip, live commentary feed, and the concierge chat bubble](docs/companion-screen.png)

The whole product is **one screen, two ways of talking to a fan**:

| | **Commentator** (you build, ADK) | **Concierge** (you build, CX low-code) |
|---|---|---|
| Mode | **PUSH** — talks *at* you, continuously | **PULL** — answers *when* you ask |
| Surface | the scrolling live commentary feed | the chat bubble, bottom-right |
| Knows | the live race ("now") | now + history + rules + the wider world |
| Reads | Firestore "now" via given frame tools | the subagent, the knowledge stores, Google Search |

They are not two chatbots. The commentator is a *broadcaster*; the concierge is
the *ask-anything bot*. Composing a **custom live agent** next to a **managed
CX bot** on one surface is the whole point.

## What makes the commentator talk

A real broadcaster is *never quiet* — they keep a running story going and lean in
when something happens. That's the design here, and the important part is that
**the model never decides when to speak.** A deterministic loop does.

`frontend/commentator_loop.py` runs a continuous beat:

1. **Read** Firestore "now" (the field) and the events since the last line.
2. **Rank** them with `shared/scorer.py` — pure, deterministic weights
   (overtakes, Attack Mode, position swings, race control), **boosted toward the
   front of the field and toward the car the fan has selected.**
3. **Narrate** — hand the model the top action + the running order + *the last few
   lines it just said*, and get back 2–3 flowing sentences that continue the call.
   It emits on every beat.

**How fast is the beat?** Two dials in `frontend/commentator_loop.py` set the
rhythm: `poll_s` (how often it reads Firestore, default **~2s**) and
`reading_gap_s` (the pause it takes *after* each line lands, default **~4s** — so
the next line is ready about when a fan finishes reading the last). The real
spacing between lines is roughly *model generation time + `reading_gap_s`*. Both
are knobs: shrink them and the commentary gets chattier and more immediate; grow
them and it calms down. This is also why you **build at 2× and demo at 1×** — at
high replay speed the race outruns a fixed beat and the lines start to lag.

> **The idea to take away:** because the commentary never goes quiet, the
> deterministic code's job isn't to decide *whether* to talk — it's to decide
> *what to talk about*. The code picks the facts; the model chooses the words.

**Selection** is the distinctive beat. A fan clicks a car → the UI sends
`{type:"select", car_number}` over the websocket → the loop boosts that car in
the scorer and tells the model to lead with it. Click away → back to the whole
field. The commentator "follows what you're watching."

**Honesty:** it narrates only from the snapshot the loop pins for it. It speaks
in *positions and order* — never a gap in seconds, because the data is GPS positions,
not time-gap telemetry.

## The journey of a fan's question

A fan taps the concierge bubble and asks "how's car 13 right now?" The **CX
concierge** is an *orchestrator* — it picks a tool and answers from it, never
from its own memory:

- **Live / in-race** ("how's car 13 now?", "who's leading?") → `ask_race_data`
  (an OpenAPI tool → the given **subagent** → Firestore "now" / BigQuery "then").
- **Drivers, teams, rules** ("tell me about Vandoorne", "what's Attack Mode?") →
  `fe_knowledge` (the RAG data stores).
- **Current / real-world / off-dataset** → `google_search`.

And it's **time-honest**: ask "who wins?" and it refuses — the subagent only
sees up to the replay's current moment, and the persona closes the Google-Search
spoiler back door too. That refusal is the design, not a limitation.

Meanwhile the commentator keeps pushing its feed, and every panel — the map
dots, the gap strip, the running order — rides the same 1 Hz state broadcast
over the websocket. Two voices, one race, one screen.

## The file map

**YOURS — the two voices:**

| Voice | Where | What you do |
|---|---|---|
| Commentator | `starter/commentator/prompts.py` | **the main lesson** — author the broadcast persona (third-person, front-of-field, selection-aware, honest) |
| Commentator | `starter/commentator/agent.py` | one short wiring step — build `root_agent` from your persona + the given tools |
| Concierge | CX Agent Studio (in the console) | build the agent, wire its 3 tools, ground it, embed the widget — walkthrough in Challenge 5 of the Student Guide |

**That's the whole list.** Two files and a browser tab. Everything below is
context, not homework.

**IF YOU'RE CURIOUS — given, and none of it required:**

You can build the entire commentator without opening any of these. The Student
Guide shows you the one thing you actually need — a filled-in example of the exact
prompt your agent receives each beat — right where you need it, in Challenge 1. So
read these because you *want* to know how the machine works, or when you reach the
stretch goals. Not before.

- `shared/scorer.py` — the director: what's worth talking about, field-wide
  significance plus the selected-car boost. **The one to read first**, and the one
  the first stretch goal has you tune.
- `frontend/commentator_loop.py` — the continuous beat (poll → rank → narrate) and
  how a fan's click threads through it. `reading_gap_s` lives here.
- `starter/commentator/tools/frame_tools.py` — the field-wide live tools
  (`get_field_state(selected_car)` + friends). You register these on your agent;
  you never write them, and the loop feeds it the snapshot anyway.
- `shared/models.py` — the Pydantic contract for RaceState/Event.

**PLUMBING — works, ignore unless curious:**

`frontend/` (the companion UI, the loop, TTS) · `state_writer/` (the worker pool)
· `simulator/` · `race_data_subagent/` (the given time-honest subagent) ·
`cx_concierge/grounding/` (the authored profiles + rules) · `setup/` and
`deploy/` (idempotent provisioning) · `scripts/` (test harnesses — run them,
don't edit them) · `notebooks/` (one-time data prep) · `solution/` (the answer key).

## Six facts that will save you a debugging hour

1. **Every new Cloud Shell tab needs `source activate.sh`.** It sets your venv,
   `PROJECT_ID`, and `AGENT_PACKAGE`. Env/venv complaints are always this — and
   they're doubly likely if you're using the small terminal *inside* the Cloud
   Shell **Editor**. Don't. That one doesn't get the environment even after you
   source it. Run commands in the **main Cloud Shell terminal**; use the Editor to
   edit files.
2. **Stuck on the commentator? Flip the seam.** `AGENT_PACKAGE=solution.commentator`
   runs the reference; `solution/commentator/prompts.py` is the answer key. Your
   build is `starter.commentator` (the default).
3. **The commentator narrates from the snapshot — with essentially zero tool
   calls.** The loop hands it the moment; it's a *live* call, so speed matters and
   it speaks in positions, never invented seconds.
4. **Build and test at 2×, demo at 1×.** At high replay speed the model's thinking
   lags the race — lines get stale, not wrong.
5. **The CX widget loads its SDK from `gstatic.com` and needs the deployment's
   *Public Access* on.** Give it a couple of seconds to show the bubble. The
   fastest place to test the concierge's *answers* is the Simulator inside CX
   Agent Studio, before you ever embed it.
6. **A sudden `403`/`404` or "Account not found" in Cloud Shell? Check the project
   first, then re-authenticate.** If a command that worked earlier starts failing
   with a permissions-looking error — a `403`, a `404 NOT_FOUND`, "Account not
   found for email…", or a Regional Access Boundary message — it's your session,
   not your code. **Check the project ID in your prompt's yellow parentheses: it
   must start with `qwiklabs-gcp-`.** A Cloud Shell that went to sleep and
   reconnected often comes back on the wrong one. Fix with
   `gcloud config set project <id>` (or just close the Cloud Shell tab and relaunch
   it), then `cd ~/formula-e-fan-concierge && source activate.sh`. Only if the
   project was already correct do you need `gcloud auth login`.
