# Formula E — The Race-Day Companion

> ## 👋 Start here
>
> You're building the two voices of a live-race fan app: a **Commentator** that
> calls the race play-by-play, and a **Concierge** chat bot that answers anything
> a fan asks. A recorded Formula E race — the 2024 Berlin E-Prix — replays through
> your project as if it were live. Everything the two voices depend on is already
> running for you; you build the voices.
>
> **Pick your path:**
>
> - **Building today?** → open **[STUDENT_GUIDE.md](STUDENT_GUIDE.md)** and do **Step 0**. That's your whole day.
> - **Want the big picture first?** → **[HOW_IT_WORKS.md](HOW_IT_WORKS.md)** — a ten-minute orientation.
> - **Running the event?** → **[RUN_OF_SHOW.md](RUN_OF_SHOW.md)** (morning-of + minute-by-minute) and **[DEMO.md](DEMO.md)** (the demo you drive).
>
> First move, in a Cloud Shell tab at the repo root:
>
> ```bash
> source activate.sh
> python setup/verify_checks.py     # should print a green "RaceState fresh"
> ```

---

## What you're building

A second-screen fan companion over the Berlin 2024 (Round 10) replay. One screen,
two ways of talking to a fan:

- **The Commentator** (you build — **ADK** + Gemini) — a live broadcaster. Narrates
  the whole field in third person; when a fan clicks a car, it narrows focus to that
  car. Continuous play-by-play: it's never quiet.
- **The Concierge** (you build — **CX Agent Studio**, low-code) — the chat bubble.
  Answers anything a fan asks, grounded on driver/team/rules knowledge, live race
  data, and Google Search — and stays spoiler-free.

The **front end is given** (interactive track map + running-order gap strip + live
commentary feed + the chat bubble), and so is everything underneath it.

## What's already running (the given stack)

You don't build any of this — it's stood up for you so the two voices have a live
race to talk about:

- a **simulator** replaying the race, one frame per race-second, to Pub/Sub;
- a **State Writer** worker pool turning frames into Firestore "now";
- **BigQuery** + an **MCP Toolbox** holding the race history and ten seasons of careers ("then");
- a given, time-honest **race-data subagent** the Concierge calls for live/stats questions;
- the **companion UI** itself.

See **[HOW_IT_WORKS.md](HOW_IT_WORKS.md)** for how these fit together.

## The day

Your work is a short series of challenges in **[STUDENT_GUIDE.md](STUDENT_GUIDE.md)**:
get the commentator talking, give it a broadcaster's voice, make it follow the car a
fan selects, put it on the air, then build the Concierge in CX Agent Studio and embed
it. Each challenge has a *test-it* milestone and a *stuck?* escape hatch. First the
commentator (roughly the first half), then the concierge.

---

<details>
<summary><strong>Under the hood — repo layout (maintainers)</strong></summary>

```
simulator/        Race replayer (Cloud Run) → Pub/Sub.
state_writer/     Pub/Sub PULL → Firestore "now" (Cloud Run Worker Pool).
toolbox/          MCP Toolbox — curated BigQuery tools.
shared/           Pydantic models, the scorer (the "director"), Firestore reader.
setup/            Numbered setup scripts 1–6 (+ all.sh, verify) — the data plane.
deploy/           Per-service deploy scripts.
frontend/         The given fan UI (map, gap strip, commentary feed, CX widget) + the commentator loop.
race_data_subagent/  The given time-honest ADK agent CX calls (POST /ask_race_data).
scripts/          Local test / smoke / probe utilities.
notebooks/        One-time data prep (track outline, BigQuery load).

starter/          What attendees build INTO (blanks + TODOs):
  commentator/         ADK broadcaster — prompts.py + agent.py
  cx_concierge/        grounding assets for the concierge
solution/         Reference build (the answer key; the escape hatches point here).
spec/             Architecture + conversion specs (source of truth for the build).
```

**Stand up the whole data plane:** `source activate.sh` then `bash setup/all.sh`
(steps 1–6, ~10–20 min, idempotent). The subagent deploys separately with
`setup/7_deploy_subagent.sh`. **Coming back to a project you already built?** See
**`DAILY_STARTUP.md`**. Event operators: **[RUN_OF_SHOW.md](RUN_OF_SHOW.md)** has the
full provisioning sequence.

</details>
