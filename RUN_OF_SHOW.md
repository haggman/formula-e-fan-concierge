# Run of show — the Race-Day Companion

This is the operator's guide for the person **running** the event: what to build
the morning of, how to open the room, and how to keep an individual, hands-on
hackathon moving. Attendees never read this file — they read `STUDENT_GUIDE.md`.
You read this one.

The format is an **individual hackathon**: every attendee works in their own
Qwiklabs project, at their own pace, through the challenges in `STUDENT_GUIDE.md`.
No teams, no shared repo, no merge logistics. Your job is to stand up a demo,
open strong, and unblock people.

---

## The day at a glance

| Phase | Wall clock | You're doing |
|---|---|---|
| **Morning-of** | T−2h to T−45m | Build *your* stack, build the reference concierge, rehearse the demo |
| **Pre-flight** | T−15m | Your stack (and the dry-run project) green; demo tab open |
| **Open the room** | T+0 to ~T+20m | Log-in, pull the repo, "look at this page," the two-minute demo, frame the challenge |
| **Step 0 — their setup** | ~20–25m | They run `setup/all.sh` and create the two data stores. **Mostly waiting** — this is your window to circulate and catch wrong-project problems early. They read `HOW_IT_WORKS.md` while it churns. |
| **The build (part 1)** | ~90–100m | Attendees build the **commentator** (Challenges 1–4). You circulate. |
| **The build (part 2)** | ~60–90m | Attendees build the **concierge** (Challenge 5) in CX Agent Studio |
| **Wrap** | last 20m | A couple of demos, the two-voices takeaway, where to go next |

**Read that total honestly: the full run is ~3.5–4 hours of floor time.** Step 0 is
real time on the clock even though nobody writes code during it — don't let it hide
inside "part 1."

**In a 2–3 hour slot, decide your cut before you walk in.** In order of preference:

1. **Pre-provision.** If attendees' projects can get through `setup/all.sh` and the
   data-store creation *before* the session starts, you win back the whole ~25
   minutes and the day fits comfortably. Biggest lever you have.
2. **Make Challenge 5 the stretch.** Get everyone to a talking commentator
   (Challenges 1–4), demo *your* concierge from the front, and hand Challenge 5 out
   as take-home. The commentator is the core deliverable.
3. **Trim Challenge 5 to steps 1–3.** Search plus the live-race subagent, skipping
   `fe_knowledge` and the widget embed. They still watch the orchestrator refuse a
   spoiler, which is the beat that lands.

Whichever you pick, pick it in advance — a room that runs out of clock mid-CX ends
on a half-built agent, and that's the one bad ending available here.

---

## What each attendee needs (read this first)

Before an attendee can build the voices, the given stack has to be **up and running**
in their own Qwiklabs project — the two voices only make sense against a live race.
**In this lab, attendees stand it up themselves as Step 0** (it's the first thing they
do). Here's what has to come up:

- the **data plane** up — simulator → Pub/Sub → State Writer → Firestore "now"
  (this is what the commentator narrates);
- the **race-data subagent** deployed (this is what the concierge calls for live
  and stats questions);
- the **knowledge data stores** created and **finished indexing** (driver/team
  profiles + rules — what the concierge grounds on);
- the **repo cloned** into Cloud Shell.

**The timing to know:** the data stores take **~10–15 minutes to index** after
they're created, and they're unusable until they finish. So attendees create them
**at the very start (Step 0)**, in parallel with the backend build — the indexing
then runs quietly in the background while they build the commentator, and is ready
by the time they reach the concierge (Challenge 5). Everything else — `setup/all.sh`,
which stands up the data plane *and* the subagent in one command — is idempotent and
takes ~20 min; the indexing is the long pole, which is why it goes first.

**How it gets stood up.** Attendees provision their own project in **Step 0** —
`STUDENT_GUIDE.md` walks them through it. The first thing they do is
`source activate.sh && bash setup/all.sh` (one command: the whole backend, ending on
a green-light check), and in parallel they create the two data stores over **your
pre-staged shared grounding bucket**. Budget ~20 minutes of "setup running in the
background" and have them read `HOW_IT_WORKS.md` while it churns.

> **Walk it end-to-end in a throwaway project a day ahead** — that dry run is where
> you'll catch a stale image, a missing API, credentials that need re-authing, or a
> data store that never finished indexing.

---

## Morning-of: build your stack

You need your **own** project, fully built, to demo from and to answer questions
against. Do this ~2 hours before doors — the data-store indexing is why you start
early.

**1 · The whole backend (~20 min, mostly unattended).** New Cloud Shell tab, repo root:

```bash
source activate.sh
bash setup/all.sh    # steps 1–7: APIs, BigQuery, Toolbox, Firestore, State Writer, Simulator, subagent + verify
source activate.sh   # re-source once it's up — picks up the new service URLs into your shell
echo "$SUBAGENT_URL" # you'll paste this into the concierge's OpenAPI tool
```

`setup/all.sh` stands up the data plane **and** the race-data subagent (in LLM mode)
in one command, ending on a six-check green light. If a step fails, just rerun it —
completed steps fast-forward. Re-run `source activate.sh` afterward so `$SUBAGENT_URL`
(and the other service URLs) are loaded into your shell.

**2 · Create the data stores NOW (they index while you work).** The grounding
corpus already lives in your **shared, pre-staged bucket** (the same one attendees
point at), so there's no staging step — just create the two stores over it:
*FE Rules* and *Driver and Team Profiles*. These are the exact steps your attendees
follow in **`STUDENT_GUIDE.md` → Step 0 → section 3** (or see `BUILD_CONCIERGE.md`
Step 1). Create them, then leave them — they'll finish indexing while you do the
next step.

> The store-creation click-path in the Student Guide was re-sequenced to match the
> current console: **Continue** between pages, **Document processing options** has to
> be expanded before the Layout Parser is visible, and the last page asks you to pick
> **General pricing** before **Create**. If you're working from muscle memory, follow
> the guide's steps rather than your own — and if the console has drifted again,
> that's the first thing to fix before the event.

**3 · Build the reference concierge** while the stores index. Work through the rest
of `BUILD_CONCIERGE.md`: create the CX agent, wire `google_search` and
`ask_race_data` (paste `$SUBAGENT_URL`), set the spoiler-safe persona, test each
tool in the **CX Simulator**, then attach `fe_knowledge` once the stores show
*indexed*. Finish by embedding the widget (the snippet the deploy panel gives you)
into `frontend/static/index.html` — or just keep the CX Simulator handy if you'd
rather demo the concierge there.

**4 · Rehearse the demo.** See `DEMO.md` for the full script. Quick version:

```bash
RUN_SOLUTION=1 FRESH=1 SPEED=2 bash demo.sh    # the finished commentator, fresh race from the grid, 2×
```

Open **Web Preview → port 8080**. Confirm: dots move on the map, the gap strip
sorts, the commentary feed is *talking continuously*, clicking a car narrows the
call, and the concierge bubble answers a live question and refuses a spoiler. Then
knock the speed back to 1× for the real thing (`RUN_SOLUTION=1 bash demo.sh`).

> **For a rock-solid demo URL:** `demo.sh` runs through your Cloud Shell's Web
> Preview, which can time out if you step away mid-event. If you'd rather demo from
> a URL that stays up, deploy the page to Cloud Run once — `bash
> deploy/deploy_frontend.sh` (reference commentator by default) — and demo from the
> public URL it prints. Your concierge rides along once its Deployment ID is in
> `index.html`.

---

## Pre-flight (T−15)

- **Green lights.** Confirm *your* stack is green (`source activate.sh && bash
  setup/verify.sh` → "RaceState fresh"), and that the throwaway attendee project from
  your day-ahead dry run is still green. (A fresh attendee project takes ~20 min to
  stand up, so proving the self-serve path is a day-ahead job — not a T−15 one.)
- **Data stores indexed** in yours (and in the dry-run project). If they still say
  *indexing*, the concierge won't ground — but attendees don't hit that until
  Challenge 5, so it's about your own demo here.
- **Your demo tab is already open** on Web Preview 8080, race running at 1×,
  commentary flowing. Don't launch it cold in front of the room.
- **The one link on the board:** the **repo URL**. That's all they need to type.

---

## Open the room (first ~20 minutes)

Keep the opening tight — the demo does the selling, not you.

**1 · Get everyone in (a few minutes).** "Log into Qwiklabs and open your lab.
Open **Cloud Shell**. Clone the repo:" — put the `git clone …` URL on the board —
"then in the repo, look at the **README**. That page tells you exactly where to go."

**Two things worth saying out loud to the whole room, once, right here:**

1. **"Check the project ID in your Cloud Shell prompt — it should start with
   `qwiklabs-gcp-`."** It shows in **yellow parentheses** in the prompt and on the
   terminal tab. Nearly every permissions-flavoured error later in the day
   (`403`, `404 … account not found`, "Regional Access Boundary") traces back to a
   Cloud Shell attached to the wrong project — usually after it slept and
   reconnected. Getting the room to eyeball this now saves a scatter of identical
   "it's broken" hands ten minutes in.
   *(This replaces the old advice to have everyone run `gcloud auth login` up
   front. Google has largely fixed the underlying issue, and the Student Guide no
   longer opens with it — it's now a troubleshooting move, not a first step.)*
2. **"Run your commands in the real Cloud Shell terminal, not the little terminal
   inside the Editor."** The embedded one doesn't pick up the environment
   `activate.sh` sets, and the failures it produces look like broken code. Your
   experienced VS Code people are the most likely to trip on this, because the
   Editor's terminal is exactly where they expect it to be.

The README is deliberately the landing page: it routes them to `STUDENT_GUIDE.md`
(what they'll build), `HOW_IT_WORKS.md` (the ten-minute picture), and gives them
their literal first command. You don't have to narrate any of that — point at the
page and let it do the work.

**2 · The two-minute demo.** Switch to your open demo tab. Don't explain the
architecture yet — just let them watch it: the map with cars moving, the running
order shuffling, and the commentary feed *calling the race out loud in text*. Click
a car — point out the commentary swings to follow it. Then open the chat bubble and
ask it something live ("who's leading right now?"), then ask it to spoil the result
("who wins?") and let it **refuse**. That refusal is the "oh, nice" moment — it's
the whole design in one beat.

**3 · Frame the challenge (two minutes).** "Everything you just saw is running in
your project already. You're going to build the **two voices**: first the
**commentator** — the play-by-play you just heard — and then the **concierge** —
that chat bubble. You'll do it as a series of small challenges. Each one has a
*test it* step so you know it works, and a *stuck?* escape hatch so you're never
blocked. Start at **Step 0** in the Student Guide. Go."

> **Point at the diagram.** The Student Guide now opens with the architecture
> picture (`docs/architecture.svg`, the same one in the README) split into three
> bands — the race replaying, the two voices, the fan's screen. It's worth thirty
> seconds on screen: *"bands 1 and 3 are given and get built by one command. Band 2
> is the only thing you write today."* That framing does a lot of work — it tells
> them up front how small their surface area is, which is the thing that keeps
> people from wandering into the plumbing.
>
> Say plainly that **`solution/` is a complete answer key and they're allowed to
> read it.** The guide says so now ("You are never stranded"), and it lands better
> coming from you too. Nobody is grading them; a stuck attendee who reads the
> answer and ships still learns more than one who burns thirty minutes on a keyword
> argument.

**4 · Set the rhythm.** Tell them you'll be circulating, that the first real
milestone is **"get it talking"** (Challenge 1), and roughly when you expect the
room to move from the commentator to the concierge.

---

## During the build

**Part 1 — the commentator (Challenges 1–4).** This is `starter/commentator/`,
two files: `prompts.py` (the persona — the main lesson) and `agent.py` (one short
wiring step). They test standalone with `scripts/local_commentator.py` before ever
touching the full app, then put it on the air with `bash demo.sh` at Challenge 4.
Each test starts with `bash scripts/race_reset_for_test.sh`, which rewinds the
replay to a lively mid-race point — so "my commentator has nothing to say" almost
always means they skipped that.

Watch for:

- **"Nothing happens / env errors"** → they opened a new Cloud Shell tab and forgot
  `source activate.sh`. This is 80% of early stumbles. Say it once to the whole room.
- **"It's talking but it's flat / repeats itself"** → that's the *point* of
  Challenge 2 (the voice). Don't fix it for them — point at the persona in
  `prompts.py` and the reference in `solution/commentator/prompts.py`.
- **"It won't follow the car I click"** → Challenge 3. The selection beat is the
  distinctive one; let them discover the `--select` flag and the scorer boost.
- **Anyone truly stuck** → `RUN_SOLUTION=1 bash demo.sh` runs the reference so they
  can *see the target*, then diff their prompt against the answer key. (Same thing
  as `AGENT_PACKAGE=solution.commentator`; use the `RUN_SOLUTION=1` form because
  that's what the Student Guide tells them.) Unblocking, not skipping.
- **The field strip looks broken on first load at Challenge 4** — one or two cars
  spread out and the rest jammed behind the **"well behind"** divider. This was a
  real bug in `frontend/static/index.html`: the strip's per-car progress tracking
  only re-seeded on a *backward* jump, and `race_reset_for_test.sh` jumps *forward*
  (grid → 15:00). **Fixed** — it now re-seeds on a jump in either direction.
  Clicking RESTART on the SIM bar also clears it. If someone cloned before the fix,
  a hard-reload of the page picks it up.

**Milestone to call out:** when someone's own commentator is narrating on Web
Preview 8080, they've cleared the core deliverable. Celebrate it out loud — it pulls the
room forward.

**Part 2 — the concierge (Challenge 5).** This moves to the browser: CX Agent
Studio, following **Challenge 5 in the Student Guide** (the full click-by-click
walkthrough is inline there — attendees don't need `BUILD_CONCIERGE.md`, which is
your operator reference). It's low-code, so the failure modes are different:

- **The subagent tool 401/403s** → the OpenAPI tool's auth; re-open CX once and/or
  re-check `$SUBAGENT_URL`. Note in `BUILD_CONCIERGE.md`.
- **The first live-race question takes forever** → it shouldn't any more.
  `race-data-subagent` now deploys with `--min-instances=1`, so it stays warm
  instead of paying an image-pull-plus-ADK-init cold start on the first call. If you
  *do* see a 20-second first answer, that project's subagent predates the fix — re-run
  `bash setup/7_deploy_subagent.sh`.
- **Wrong browser window for CX Agent Studio** → `ces.cloud.google.com` has to be
  opened in the **same incognito window** they're using for Google Cloud, in a new
  tab. Clicking the link out of the guide opens it in their personal browser profile,
  signed in as the wrong account, with no `qwiklabs-gcp-` project in the picker. Say
  this once when the room moves to Challenge 5 and you'll save several hands.
- **`fe_knowledge` returns nothing** → the data store isn't finished indexing (or
  they pointed at the wrong folder). This is why the stores get created back in Step 0 — so they have the whole commentator build to finish indexing.
- **It spoils the result** → the persona/instructions aren't closing the
  Google-Search back door. Point them at the spoiler-safe persona in the guide.

Fastest place to test the concierge's *answers* is the **CX Simulator**, before
anyone fights the embedded widget.

---

## The wrap (last ~20 minutes)

- **Two or three demos.** Pull up a couple of attendees' commentators — the voices
  will genuinely differ, which is the fun of it. If anyone embedded a working
  concierge, demo the refuse-to-spoil moment again.
- **Land the takeaway:** they built a **custom live agent** (ADK commentator) and a
  **managed low-code agent** (CX concierge) and composed them on *one* surface. Two
  voices, one race. That composition is the transferable idea.
- **Where next:** the `Stretch` section in `STUDENT_GUIDE.md`, and `HOW_IT_WORKS.md`
  for anyone who wants to understand the plumbing they were handed.

> **Running the demos?** The Student Guide's **Question bank** is now a proper
> menu — grouped by what each question proves (grounding, voice, coverage,
> selection for the commentator; each tool's routing plus the refusals for the
> concierge). Pull demo questions from there rather than improvising, and for the
> concierge expand the **"N Steps"** row so the room sees *which tool* it chose.
> The routing is the lesson as much as the answer is.

---

## If the room is healthy / if the room is stuck

**Healthy** (most are on Challenge 3–4 by mid-morning): push the stretch goals —
richer selection behavior, a sharper persona, getting the concierge fully embedded
in the page rather than just the CX Simulator.

**Stuck** (the room is quiet, people are heads-down and frustrated): the usual
cause is an environment issue, not a code issue. Do a **whole-room reset**: "Every
tab, `source activate.sh`. Anyone red on `setup/verify.sh`, hand up." Fix the data
plane for the room before you debug anyone's prompt. If time is slipping, make the
concierge **optional** and get everyone to a talking commentator — that's the win.

---

## Troubleshooting (quick reference)

| Symptom | Most likely cause | Move |
|---|---|---|
| A command suddenly fails with `403` / `404 … account not found` / "Regional Access Boundary" | **Cloud Shell on the wrong project** (most common — especially after it slept and reconnected), *or* stale CLI credentials | **First**: check the project ID in the prompt's yellow parentheses — it must start with `qwiklabs-gcp-`. Fix with `gcloud config set project <id>`, or just close and relaunch the Cloud Shell tab. **Then** `cd ~/formula-e-fan-concierge && source activate.sh`. **If the project was already right**: `gcloud auth login`, re-source, retry. |
| Field strip shows 1–2 cars and everything else behind "well behind" | per-car progress seeds stranded by `race_reset_for_test.sh`'s **forward** jump | **Fixed** in `frontend/static/index.html`. Older clone → hard-reload, or click RESTART on the SIM bar. |
| First concierge live-race answer takes ~20s | that project's `race-data-subagent` predates the `--min-instances=1` fix (cold start) | `bash setup/7_deploy_subagent.sh` |
| CX Agent Studio shows no `qwiklabs-gcp-` project | opened in the wrong browser window | open `ces.cloud.google.com` in a **new tab of the incognito window** they use for Google Cloud |
| Creating the first CX agent errors out | CES service still spinning up in a fresh project | **click Create again** — the second attempt goes through |
| Commands that read the race **HANG** (`verify.sh`, `test_frame_tools.py`, `local_commentator.py` sit with no output and no error) | stale **Application Default Credentials** — the #1 mystery time-sink | **`gcloud auth application-default login`**, then `source activate.sh`. This is *different* from `gcloud auth login` above (that fixes the CLI; ADC is what the Python clients use). `activate.sh` warns about it at the top. |
| `setup/verify.sh` red / no "RaceState fresh" | data plane not up in this project, or race paused | rerun `bash setup/all.sh`; `curl $SIM_URL/resume` |
| "My commentator has nothing to say" | the replay played once and is now sitting at the finished race | `bash scripts/race_reset_for_test.sh` rewinds it to a lively mid-race point (students run this before each test) |
| Commentary feed silent | `source activate.sh` skipped; or sim paused | re-source; check the simulator is running |
| Web Preview shows a stale page | Cloud Shell proxy cache | hard-reload; the header shows a build tag — confirm it changed |
| Commentator lines feel stale | replay speed too high | build/test at 2×, **demo at 1×** |
| Concierge `fe_knowledge` empty | data store still indexing | wait for *indexed*; this is why they’re created back in Step 0 |
| Concierge OpenAPI tool 401/403 | CES service-agent auth | re-open CX; re-check `$SUBAGENT_URL`; re-run the subagent deploy |
| Concierge spoils the result | persona not closing the search back door | apply the spoiler-safe persona from `BUILD_CONCIERGE.md` |

For the demo script itself — what to click, in what order, and the lines that land
— see **`DEMO.md`**.
