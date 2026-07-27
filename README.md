# Formula E — The Race-Day Companion

> ## 👋 Start here
>
> **What is this?** **Formula E** is the all-electric world championship — think
> Formula 1, but battery-powered single-seaters racing wheel-to-wheel on tight
> city-street circuits. This project is a second-screen **fan companion** for one
> race, the **2024 Berlin E-Prix**. A recording of that race replays through your
> project as if it were happening live, and you build the two "voices" that bring
> it to life for a fan:
>
> - a **Commentator** that calls the race play-by-play, and
> - a **Concierge** chat bot that answers anything a fan asks.
>
> Everything the two voices depend on — the live race feed, the race's history, the
> companion screen itself — is already running for you. **You build the voices.**
>
> ### Pick your path
>
> | You are… | Go to | Your first move |
> |---|---|---|
> | **Building today** | **[STUDENT_GUIDE.md](STUDENT_GUIDE.md)** → Step 0 | Open a Cloud Shell tab, do Step 0 (it kicks off a ~20-minute build, so start it *first*), then work the challenges. You write code in exactly two files. |
> | **Running the event** | **[RUN_OF_SHOW.md](RUN_OF_SHOW.md)** + **[DEMO.md](DEMO.md)** | `source activate.sh && bash setup/all.sh` — stand up your demo stack |
> | **Want the big picture** | **[HOW_IT_WORKS.md](HOW_IT_WORKS.md)** | Read the ten-minute orientation, then come back |

---

## What you're building

A little more of the setting: a Formula E race is short and frantic — around 45
minutes, no refueling, with a signature twist called **Attack Mode** where a
driver leaves the racing line to grab a temporary power boost. Positions change
constantly and the story is always moving. That's exactly what makes it fun to
narrate, and what makes a fan want a companion screen while they watch.

Your companion is **one screen, two ways of talking to a fan**:

- **The Commentator** (you build — **ADK** + Gemini). A live broadcaster. It narrates
  the whole field in third person and, when a fan clicks a car, narrows its focus to
  that car. It's a *continuous* play-by-play — like a real commentator, it's never
  quiet.
- **The Concierge** (you build — **CX Agent Studio**, no code). The chat bubble in the
  corner, built entirely in a browser console: you write its job description in plain
  English and click to attach the tools it may use. It answers anything a fan asks —
  about the live race, a driver, a team, the rules, or the wider world — always
  grounded, never from memory, and it won't spoil a result the replay hasn't reached
  yet.

## The pieces

Grey is given and already running; amber is what you build. Two voices, one race,
one screen:

![Architecture — the given stack and the two voices you build](docs/architecture.svg)

That's the whole system at a glance. For the ten-minute tour of how a frame becomes
"now," why the commentator never goes quiet, and how a fan's question gets a grounded
answer, read **[HOW_IT_WORKS.md](HOW_IT_WORKS.md)**.

---

<details>
<summary><strong>Under the hood — repo layout (maintainers)</strong></summary>

```
simulator/        Race replayer (Cloud Run) → Pub/Sub.
state_writer/     Pub/Sub PULL → Firestore "now" (Cloud Run Worker Pool).
toolbox/          MCP Toolbox — curated BigQuery tools (the "then").
shared/           Pydantic models, the scorer (the "director"), Firestore reader.
setup/            Numbered scripts 1–7 (+ all.sh, verify) = the whole backend (data plane + subagent).
deploy/           Per-service deploy scripts + runbooks.
frontend/         The given fan UI (map, gap strip, commentary feed, CX widget) + the commentator loop.
scripts/          Local test / smoke / probe utilities (run them, don't edit them).
notebooks/        One-time data prep (track outline, BigQuery load).
docs/             architecture.svg — the single source-of-truth diagram (embedded above).

starter/          What attendees build INTO (blanks + TODOs):
  commentator/         ADK broadcaster — prompts.py + agent.py  ← THE lesson, and the
                       only thing attendees write code in during this event
  cx_concierge/        grounding assets for the CX concierge (reference material, not a build target)
  race_data_subagent/  ⚠ NOT built during this event. It IS fully stubbed (TODO(student)
                       in every file) because it's a genuine build exercise — but here it
                       is GIVEN: setup/all.sh deploys the solution/ version and attendees
                       only paste its URL into a CX tool. Its README reads like an
                       assignment and has some dead links; a curious attendee who opens it
                       will think they're supposed to build it. Either ignore it or gate
                       it explicitly behind a stretch goal.
solution/         Reference build of all three packages (the answer key; the "stuck?" escape hatches point here).
```

**Stand up the whole backend:** `source activate.sh` then `bash setup/all.sh`
(steps 1–7 — data plane *and* the race-data subagent in LLM mode — ~20 min,
idempotent, ends on a six-check green light). The subagent deploys from the
`solution` package (the given reference); run `setup/7_deploy_subagent.sh` on its
own only if you want to redeploy just that service. **Coming back to a project you
already built?** See **`DAILY_STARTUP.md`**. Event operators:
**[RUN_OF_SHOW.md](RUN_OF_SHOW.md)** has the full provisioning sequence and timing.

**Editing the diagram?** `docs/architecture.svg` is the one place — every doc that
shows it references that file, so a single edit updates them all.

</details>
