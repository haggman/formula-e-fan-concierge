# Commentator — STARTER

Build the live **broadcast commentator** for the Berlin R10 replay: a third-person
voice that narrates the whole field ("out of turn 2, car 5 is through on car 6")
and **narrows focus to the car the fan selects**, spoken aloud via TTS.

> **The Student Guide is the build.** Work `STUDENT_GUIDE.md` Challenges 1–4 — it
> has the walkthrough, the tests, and the "what working looks like" for each step.
> This file is just a map of the folder you're standing in.

## You build TWO files

Everything else is given working infrastructure — you should not need to read it
in depth.

| File | What you do |
|---|---|
| `prompts.py` | **The main lesson.** Author the broadcast persona: third-person, field-wide, selection-aware, TTS-friendly, honest. `build_commentary_prompt` at the bottom is given — read it, don't edit it. |
| `agent.py` | One short wiring step: construct `root_agent` from your persona + the four given tools. |

## Given (don't edit)

- `tools/frame_tools.py` — field-wide live tools over Firestore "now":
  `get_field_state(selected_car)` (whole field + a focus block on the selected
  car), `get_recent_events`, `get_events_in_range`, `get_field_am_status`.
- `config.py` — race scope, Attack Mode constants, the race→2024 time bridge.
- `snapshot.py` — the authoritative "moment" pinned into each prompt.

Two more given files live outside this folder. **Neither is required reading** —
open them when you're curious, or when you reach the stretch goals:

- `shared/scorer.py` — the deterministic significance scorer (field-wide, with a
  boost toward the selected car). Decides *what's worth talking about*; your
  persona decides how it sounds. The first stretch goal has you tune it.
- `frontend/commentator_loop.py` — the poll→rank→narrate loop; holds the fan's
  selection and threads it through.

## How the challenges map to this folder

| Challenge | Where the work is |
|---|---|
| **1 — Build the agent** | `agent.py` — replace `root_agent = None` with a real ADK `Agent`. Test with `scripts/local_commentator.py`; it'll be grounded but flat. |
| **2 — Give it a voice** | `prompts.py` → `ROOT_AGENT_INSTRUCTION`. The heart of the build. |
| **3 — Follow the fan's car** | `prompts.py` again — one rule that uses the "THE FAN IS WATCHING car N" line the loop already sends you. |
| **4 — Put it on the air** | No edits — `bash demo.sh` and watch your commentator drive the real page. |

## Run it

```bash
source activate.sh                    # AGENT_PACKAGE defaults to starter.commentator
bash scripts/race_reset_for_test.sh   # rewind the replay to a lively mid-race moment
python scripts/local_commentator.py --duration 150
```

Run `race_reset_for_test.sh` before **every** test — the replay plays once and then
sits at the finished race, which gives your commentator nothing to call.

Selection: send a car number to the loop (the UI does this over the websocket);
in the harness use `--select <car>` to simulate the fan clicking a car and watch
the commentary narrow.

Stuck? `solution/commentator/` is the complete answer key, file for file. Run it
with `AGENT_PACKAGE=solution.commentator python scripts/local_commentator.py`, or
put it on the page with `RUN_SOLUTION=1 bash demo.sh`.
