# Commentator — verify & run runbook

End-to-end proof of the live **broadcast commentator** (work items #9 + #4): the
field-wide frame tools + scorer, and the ADK broadcaster that narrates
the whole field and **narrows onto a selected car**. Two layers of verification:

1. **Offline (no GCP)** — runs anywhere, proves the scorer and the selection
   logic in seconds.
2. **Live (your GCP project)** — the real sim-driven end-to-end: the commentator
   calling actual replay events, and following a selected car.

Run live steps in **Cloud Shell** from the repo root with the target project
selected. The data layer here is the same one you stood up for the subagent
(`source activate.sh` → `bash setup/all.sh`) — if it's already up, skip to §2.

## 0. Offline check (do this first — no GCP needed)

```bash
source activate.sh
python scripts/verify_commentator_offline.py
```

Proves, against a seeded in-memory field: the scorer ranks field-wide
significance and boosts the selected car (a selected-car overtake outranks an
equal event elsewhere and becomes must-say); `get_field_state` returns the whole
field position-sorted and a correct `focus` block (nearest running car
ahead/behind, position gaps that widen across a retirement); and the loop fires
selection-aware (the "fan is watching car N" line + focus snapshot reach the
prompt). All ✓ = the logic is sound; the rest is environment.

## 1. Stand up the data plane (the commentator reads Firestore "now")

```bash
gcloud config set project YOUR_PROJECT_ID
export REGION=us-central1
source activate.sh
bash setup/all.sh        # 1 APIs · 2 BigQuery · 3 toolbox · 4 Firestore ·
                         # 5 state writer · 6 simulator · verify
```

The commentator only needs Firestore "now" (it does NOT query BigQuery), so once
the simulator is publishing and the state writer is filling `race_states` /
`race_events`, you're ready.

### 1.5 Start the simulator in commentator mode (curl)

The sim is the private Cloud Run service `fe-simulator`. Control it over HTTP. If
it's paused mid-race (e.g. left over from subagent testing), restart it from the
green flag and run at 2x — that's the right cadence for trigger work (380 s ≈ laps
1–11).

```bash
export SIM_URL="$(gcloud run services describe fe-simulator --region "$REGION" --format='value(status.url)')"
AUTH=(-H "Authorization: Bearer $(gcloud auth print-identity-token)")   # fe-simulator is private

# Fresh replay from the start, at 2x, running:
curl -s "${AUTH[@]}" -X POST "$SIM_URL/restart"
curl -s "${AUTH[@]}" -X POST "$SIM_URL/speed"  -H 'Content-Type: application/json' -d '{"multiplier": 2.0}'
curl -s "${AUTH[@]}" -X POST "$SIM_URL/resume"
curl -s "${AUTH[@]}" "$SIM_URL/status"          # confirm race_time_s advancing, paused:false
```

Other controls: `POST /pause` (freeze), `POST /jump {"race_time_s": N}` (seek to a
moment), `POST /speed {"multiplier": 1.0}` (real time). Re-run `GET /status` any
time to see where the replay is. Leave it running while you do the steps below.

## 2. Prove the field-wide frame tools against the live replay

```bash
# reference tools:
AGENT_PACKAGE=solution.commentator python scripts/test_frame_tools.py --live
# the student build (activate.sh default = starter.commentator):
python scripts/test_frame_tools.py --live
```

Expect ✓ on: whole field returned & position-sorted; the `focus` block for car
13 (selected car + nearest ahead/behind + gaps); recent/range event queries; the
per-car filter; field AM status. A ✗ here means the replay isn't live or
Firestore is stale, not a code bug.

## 3. Watch it commentate (the live end-to-end)

```bash
# field-wide — continuous play-by-play, front of the field:
python scripts/local_commentator.py --duration 180

# selection-aware — narrow the call onto car 13:
python scripts/local_commentator.py --select 13 --duration 180
```

The commentator is a **continuous play-by-play** caller (not sparse event
bulletins): a flowing line every few seconds that builds on the last, paced to
reading time (`--reading-gap`). The scorer is the *director* — it ranks what's
happening (front-weighted, selected-car-boosted) and the model narrates it.

What good looks like:
- **Field-wide:** a steady stream led by the front of the race and the lead battle,
  dropping down the order for a notable move or an Attack Mode play, then back to
  the front; quiet spells become "as it stands…" / storyline lines. Each line
  continues the last (no re-introducing the whole field). Third person, positions
  not seconds, no "on his gearbox" closeness.
- **`--select 13`:** the same stream, but car 13 is the main story every line —
  its battle, what just changed for it — with a glance at the front. The line in
  the UI is marked `▸ #13`.

Switch `--select` between runs to feel the narrowing. In the product the UI sends
this over the websocket (`{type:"select", car_number}`) and the loop's
`set_selection()` swaps it live mid-race.

## 4. Run the fan companion UI (#7 — the page)

`frontend/` now serves the **Race-Day Companion** page wired to the commentator:
a clickable car list, a selected-car live stats panel, and the spoken commentary
feed. `frontend/main.py` runs `CommentatorLoop`; the websocket carries state +
`{type:"radio"}` deliveries out and the fan's `{type:"select", car_number}` in.

```bash
# Cloud Shell, repo root, sim playing (see §1.5), AGENT_PACKAGE=solution.commentator:
export SIM_URL="$(gcloud run services describe fe-simulator --region "$REGION" --format='value(status.url)')"
source activate.sh
uvicorn frontend.main:app --host 0.0.0.0 --port 8080
```

Open it with **Cloud Shell → Web Preview on port 8080**. Then:
- The car list (left) updates live. **Click a car** → it highlights, the stats
  panel shows that car's position / lap / speed / energy / Attack Mode, and the
  commentary **narrows onto it** (the calls now open on that car; each is tagged
  `▸ #N`). Click it again, or hit **× field-wide**, to go back to whole-field.
- Click **🔊 LIVE AUDIO** (top right) to hear the commentary spoken (TTS) — the
  click is the browser gesture that unlocks autoplay.
- The **SIM** bar restarts / pauses / sets speed without leaving the page; the
  ask box (and hold-Space push-to-talk) puts a question to the commentator.

What proves #7 works: clicking a car changes BOTH the panel (its live stats) and
the *content* of the next commentary calls (they follow that car) — selection
travels the websocket to the loop and back.

### Track map (built — needs the outline file)

The page renders a live **track map** in the upper-left: the Tempelhof outline with a
dot per car, click a dot to follow it. It needs the GPS-derived outline file:

```bash
# 1. generate it (Colab): run notebooks/track_map_outline.ipynb -> writes track_outline.json
# 2. stage it for the frontend:
cp track_outline.json frontend/static/track_outline.json   # (or upload it there)
```

The page fetches `/track_outline.json` on load, draws the circuit, and plots each car
via the saved projection transform (so dots sit on the track). Until the file is
staged the map shows a "run the notebook" hint — the rest of the page works regardless.

### Still open

- **CX concierge chat widget** — the ask-anything bot (#5) is built but not yet
  embedded on the page. There's a marked placeholder in `index.html` (search
  "CX CONCIERGE CHAT WIDGET") for the CX/Dialogflow Messenger snippet — the
  natural "add the chatbot" bonus.
- **`setup/8_deploy_cloud.sh`** rename / Cloud Run deploy of the frontend is
  #8/deploy; this section runs it locally via uvicorn.

## Notes

- **Time-honesty is not a commentator concern.** It narrates the live moment only;
  it never queries BigQuery and has no future-leak surface (that discipline lives
  in the race-data subagent).
- **AGENT_PACKAGE seam** picks the build: `starter.commentator` (default) or
  `solution.commentator`. Same loop, same tools, the student's persona drives it.
- **Model:** `FE_MODEL` (default `gemini-4-hydrogen`, thinking level pinned to low
  by `FE_THINKING_LEVEL`); under sustained 429s the escape is another model on the
  same `global` endpoint (`export FE_MODEL=gemini-3.8-flash`), then the US
  multi-region endpoint (`export GOOGLE_CLOUD_LOCATION=us`).
- **Pace it for a busy stretch:** to demo a dramatic moment, `/jump` to a lap and
  let it **play forward** (don't pause) so events flow from there; a frozen race
  produces no triggers.
- **Tuning levers** (see `spec/frame_tools_scorer_reaim.md` §5): the commentator is
  a continuous play-by-play loop (scorer as *director*, not a gate). **Cadence** is
  `reading_gap_s` on `CommentatorLoop` (`--reading-gap` on the harness) — the pause
  after each line ≈ reading time; raise it to slow the stream, lower it to speed up.
  `max_lead_events` / `--lead-events` = how much action the model gets per line;
  `recent_window` / `--recent-window` = how many prior lines feed continuity. The
  persona narrates from the prompt (no tool calls), speaks in positions not
  seconds, and leads with the front of the field (or the selected car).
- **Selection is server-global.** The `CommentatorLoop` holds ONE selection for
  the whole process and it outlives a browser tab. The page re-syncs it on every
  websocket connect (including clearing to field-wide), so a fresh load resets it.
  If commentary ever seems stuck on one car, reload the page (or click that car
  then "× field-wide"). Ctrl-C on the harness exits cleanly (no traceback).
