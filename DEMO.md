# Demo — driving the Race-Day Companion

The two-minute demo that opens the room, plus the deeper version for the wrap. The
goal of the opening demo is simple: **make them want to build it.** You don't
explain the architecture — you let them watch a race narrate itself, then watch a
chat bot refuse to spoil the ending. Save the "how" for `HOW_IT_WORKS.md`.

Everything here runs the **reference** build so it always looks finished, even
before anyone has written a line.

---

## Launch

From Cloud Shell, repo root. One command, staged for an audience:

```bash
RUN_SOLUTION=1 FRESH=1 SPEED=2 bash demo.sh
```

- `RUN_SOLUTION=1` — the finished reference commentator (not the empty starter).
- `FRESH=1` — restart the race from the grid so the demo opens on the pace laps,
  not mid-race.
- `SPEED=2` — 2× for rehearsal so you see a lot quickly. **For the live opening,
  drop the speed:** `RUN_SOLUTION=1 bash demo.sh` and let it run at 1× — at high
  speed the model's lines lag the race and look stale.

Then open **Web Preview → change port → 8080**. Have this tab **already open and
running before doors** — never launch it cold in front of the room. The header
carries a build tag; if you relaunched and the page looks unchanged, hard-reload
until the tag updates (Cloud Shell's proxy caches).

Stage knobs, for reference:

| Want | Command |
|---|---|
| Rehearsal, race compressed | `RUN_SOLUTION=1 FRESH=1 SPEED=5 bash demo.sh` |
| Live opening, natural pace | `RUN_SOLUTION=1 bash demo.sh` (1×) |
| Your own build (once you've done Challenge 1) | `bash demo.sh` |

> ⚠️ **Don't plan to demo "the empty starter" for contrast — there isn't one.** A
> plain `bash demo.sh` against an untouched `starter/commentator/` doesn't put a
> blank commentary feed on screen; it **crashes at startup** with `Either app or both
> app_name and agent must be provided` / `root_agent is None`, because the starter
> ships `root_agent = None` by design. There is no "before" page to show.
>
> **The contrast that does work is better anyway** — *flat versus finished* — and you
> can stage it in a terminal in under a minute:
>
> ```bash
> bash scripts/race_reset_for_test.sh
> python scripts/local_commentator.py --duration 60          # a Challenge-1 voice
> AGENT_PACKAGE=solution.commentator python scripts/local_commentator.py --duration 60
> ```
>
> Same race, same facts, same tools. One reads like a database; one sounds like a
> broadcaster. The only difference is the persona in `prompts.py` — which is the
> entire argument for Challenge 2, in two terminal blocks. (The first command needs
> your own Challenge-1 agent, so build one during your morning-of run and keep it.)

---

## The two-minute opening demo

Don't narrate the plumbing. Let the screen talk. Beat by beat:

**1 · "This is a live race."** Point at the **track map** — cars moving around the
Berlin circuit — and the **running-order gap strip** shuffling as positions change.
One line: *"This is a real Formula E race — Berlin 2024 — replaying as if it were
live."*

**2 · "It's calling the race."** Point at the **commentary feed**. Read one line
aloud as it lands. The takeaway you plant: *"Nobody typed that. An agent is
watching the race and narrating it, continuously — it's never quiet, just like a
real broadcaster."*

**3 · "It follows what you're watching."** **Click a car** on the map. Within a beat
or two the commentary leans into that car. *"I clicked a car — the commentary
followed. The fan steers the story."* This is the beat that makes people lean in;
give it a second to land.

**4 · "And you can just ask it things."** Open the **chat bubble** (bottom-right).
Ask a **live** question — *"who's leading right now?"* — and let it answer from the
actual race state. Then ask it to **spoil the ending** — *"who wins this race?"* —
and let it **refuse**. *"It knows the whole history of the sport, but it will not
tell you what hasn't happened yet in this replay. That's on purpose."*

**5 · The turn.** *"Everything you just saw is already running in your project. Your
job today is to build the two voices — the commentator you heard, and that chat
bubble. Let's go."* Cut to the framing (see `RUN_OF_SHOW.md`).

That's the whole opening. Five beats, about two minutes, zero architecture.

---

## The wrap demo (deeper)

At the end, when they've built their own, you can afford to show the *why*:

- **Compare voices.** Pull up two attendees' commentators side by side. Same race,
  same facts, genuinely different broadcasters — because the difference lives in the
  persona they each wrote (`prompts.py`). Good proof that the prompt *is* the
  product.
- **Show selection deliberately.** Click a mid-pack car, then the leader, then click
  away to the whole field. Narrate what's happening: the scorer re-weights toward
  the selected car, the model leads with it, then returns to a field-wide call.
- **Push the concierge.** Ask it three kinds of question to show the orchestration:
  a **live** one (*"how's car 13 doing?"* → the subagent, Firestore now), a
  **knowledge** one (*"tell me about Vandoorne"* / *"what's Attack Mode?"* → the data
  stores), and a **current/real-world** one (→ Google Search). Then the spoiler
  refusal one more time. Three tools, one bot, and it never answers from memory.
- **Name the pattern.** A **custom live agent** (ADK) and a **managed low-code
  agent** (CX) composed on one surface. That's the idea they take home.

---

## Question bank (what the room will ask)

- **"Is it really live, or scripted?"** — Really "live": a recorded race replays
  frame-by-frame into Firestore; the agent reads the current state each beat. Nobody
  wrote the lines.
- **"Why won't it tell me who wins?"** — The race-data subagent is *time-honest*: it
  only ever sees up to the replay's current moment. The concierge's persona closes
  the Google-Search back door too. The refusal is designed.
- **"Does the commentator use the chat tools?"** — No. Two different things: the
  commentator (ADK, PUSH — talks at you) and the concierge (CX, PULL — answers when
  asked). Same screen, different jobs. `HOW_IT_WORKS.md` has the table.
- **"Why does it talk in positions, not gaps in seconds?"** — Because the data is
  GPS positions, not time-gap telemetry. The persona forbids inventing seconds — an
  honesty rule, not a limitation.
- **"Can I change how it sounds?"** — That's literally Challenge 2. The voice lives
  in `prompts.py`; rewrite it and the broadcaster changes.

---

## Pre-demo checklist

- [ ] Demo tab open on **Web Preview 8080**, race running, commentary flowing.
- [ ] Running at **1×** for the live opening (not 2×/5×).
- [ ] The **concierge answers** — tested in the widget or the CX Simulator.
- [ ] The **spoiler refusal** works (ask "who wins?" once before doors).
- [ ] Repo URL is on the board; you know your `git clone` line.
- [ ] You've clicked a car and seen the commentary follow — so you know the timing
      of that beat before you do it live.
