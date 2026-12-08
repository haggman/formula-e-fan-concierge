# Build the Formula E Race-Day Companion

You're a developer today, and you're going to build the AI that brings a live race
to life for fans. By the end you'll have **two voices** running on a real
second-screen app over the 2024 Berlin E-Prix — and you'll build each one with a
different Google technology:

1. **An AI Commentator** — an agent you write in **Python** with **Google's Agent
   Development Kit (ADK)** and a **Gemini** model. It calls the race play-by-play
   and follows whichever car the fan is watching.
2. **A Fan Concierge** — a chat bot you build in **CX Agent Studio**, Google
   Cloud's *browser-based* console for building agents **without writing code**.
   Instead of a Python file you get a canvas: you type the agent's job description
   in plain English, click to attach the tools it's allowed to use, and try it out
   in a built-in simulator. Google hosts and runs it — there's nothing to deploy
   and no server to manage. Yours will answer anything a fan asks, grounded in real
   data, and refuse to spoil the ending.

So: **ADK in code** for the commentator, **CX Agent Studio, no code** for the
concierge — two very different ways to build an agent, on the same race, in one
afternoon. Everything the two voices sit on top of — the live race feed, the track
map, the data plumbing — is already running for you. **You build the voices.**

The plan: spend roughly the first two-thirds of your time on the **Commentator**
(it's the meaty, hands-on ADK build), then the rest on the **Concierge**.

## The system, end to end

Before you start typing, spend a minute on this. It's the whole application in one
picture, and you'll see it twice more today:

![Architecture](docs/architecture.svg)

Read it top to bottom as three bands:

1. **The race, replaying live** — *given.* A simulator replays the 2024 Berlin
   E-Prix one frame per second into Pub/Sub; a worker writes each frame to
   Firestore (the **"now"**); the full recorded race and ten seasons of history sit
   in BigQuery behind a query toolbox (the **"then"**).
2. **The two voices** — **this band is yours.** The Commentator (left) and the
   Concierge (right).
3. **The fan's screen** — *given.* One companion page: track map, running-order
   strip, commentary feed, chat bubble.

Everything in grey is stood up for you by one setup command. **You build the
middle band** — and nothing else. That's the deal for the whole day.

---

## STEP 0 — Get into your lab and kick off your data build

Look back at band 1 of that diagram — the grey **"race, replaying live"** row. That
whole **data layer** (the simulator, the Pub/Sub feed, the Firestore "now", the
BigQuery "then", the query toolbox on top of it) has to be built inside *your*
project before either of your voices has anything to read. Building it takes
**15–20 minutes**, and the concierge's two knowledge stores need another
**10–15 minutes** to index on top of that.

So the very first thing you do is kick both of them off, and let them cook while
you get oriented. Don't worry about understanding every piece yet — none of this is
code you'll write or edit. This step is pure prep: **you're filling the pantry your
two voices will cook from.** You'll start *both* now.

### 1 · Get into your lab environment

Follow the presenter's instructions to log into **Qwiklabs** and **Start** the lab.
Starting the lab spins up a **temporary Google Cloud project** and a temporary
username/password — **that project is where everything today happens.** Open the
Google Cloud console for it (the lab panel has the link and the credentials). The simplest approach is to right-click the button that reads **Open Google Cloud console** and **Open link in incognito window**.

> Everything you build lives in this temporary project. When the lab ends it's
> torn down — that's expected.

### 2 · Start the backend build (Cloud Shell)

Most of your hands-on work — the whole commentator build — happens in **Cloud
Shell**, a free Linux terminal and code editor built into the console. (A few
things, like the data stores and the concierge, you'll do in the console's web UI;
this section is about the Cloud Shell part.) One minute of orientation first,
because a couple of its quirks trip people up.

**Open it** with the **Activate Cloud Shell** button (top-right of the console):

![The Activate Cloud Shell button](docs/CloudShell.png)

**Pop it out into its own tab** — Cloud Shell is far easier to work in full-screen.
Use the open-in-new-window button:

![Open Cloud Shell in its own browser tab](docs/open-in-new-tab.png)

**Know your two panes.** Cloud Shell gives you a **terminal** (where you run
commands) and a built-in **Editor** (essentially VS Code, for editing files). The
buttons up top let you toggle the Editor and terminal panes on and off:

![Toggle the terminal panel on and off](docs/toggle-terminal.png)

> ⚠️ **The one gotcha that bites everybody — including (especially) experienced VS
> Code users.** The Editor has its own little terminal panel built into it, exactly
> where you'd expect to find it in VS Code. **Don't use it.** It doesn't get the
> environment your commands need — your virtual environment, `PROJECT_ID`,
> `TOOLBOX_URL`, and the rest of the variables `activate.sh` exports are missing or
> stale in there, which produces confusing "no module named…" and "not found"
> failures in a shell that looks perfectly normal.
>
> **Run every command in the real Cloud Shell terminal** — the one you popped out
> into its own browser tab above — and use the **Editor purely for editing files.**
> With Cloud Shell in its own tab, flipping between the two is one click.

Now, in the main terminal:

1. Clone the repo and enter it (the presenter has the URL on the board):
   ```bash
   git clone https://github.com/haggman/formula-e-fan-concierge
   cd formula-e-fan-concierge
   ```
2. Set up your environment, then kick off the build:
   ```bash
   source activate.sh
   bash setup/all.sh
   ```
   `setup/all.sh` builds **the entire grey part of that architecture diagram**
   inside your project — everything your two voices will sit on top of, and none of
   it code you'll touch. It takes **~20 minutes**: the live race feed your
   **commentator** reads (Firestore "now" + BigQuery "then"), and the **race-data
   service** your **concierge** will call later (pre-built for you; you never edit
   it). It finishes by running a green-light check across every layer.
   **Leave this tab running and move on to the next step** — you'll come back when
   it's done. (`source activate.sh` is the one command you run in *every* new Cloud
   Shell tab; if anything ever complains about a missing module or environment,
   that's the fix.)

### 3 · While that runs, start the concierge's data (the data stores)

Your **Concierge** is the chat bubble in the fan UI — a chatbot that lets fans ask
questions about the race, the drivers, the teams, and the rules. To answer the
"who is this driver?" and "what does this rule mean?" questions, it reads from two
**knowledge data stores**: one holding driver & team profiles, one holding the FE
rulebook. These take **~10–15 minutes to index**, so you'll create them **now** —
while the backend build runs — and they'll be ready by the time you build the
concierge in Challenge 5. You don't need to understand the concierge yet; this is
just prep so you're never stuck waiting on an index later.

You'll build them in **AI Applications** — Google Cloud's platform for building
search and grounding over your own data. In the Cloud console's **search bar** at
the top, type **`AI Applications`** and open it (accept the terms if you're
prompted). Go to **Data Stores → Create data store** and make **two** stores.

**Store 1 — FE Rules**

1. Source: **Cloud Storage**. Kind of data: **Unstructured documents**. Sync
   frequency: **One time**.
2. For the folder, enter: `class-demo/formula-e/grounding/rules` — then
   **Continue**.
3. Expand **Document processing options** and set the parser to **Layout Parser**.
   (These are the FIA rulebook PDFs, and layout parsing preserves their
   section/clause structure so answers stay precise.) Then check **Enable table
   annotations**, **Enable image annotations**, **Enable Gemini enhancement**, and
   **Include ancestor headings in chunks**, and press **Continue**.
4. Name it **`FE Rules`**, select **General pricing**, and press **Create**.

**Store 2 — Driver and Team Profiles**

5. **Create data store** again → **Cloud Storage** / **Unstructured documents** /
   **One time**.
6. For the folder, enter: `class-demo/formula-e/grounding/profiles` — then
   **Continue**.
7. No parser changes this time — these are plain-text files, so the default parser
   is exactly right. Just press **Continue**.
8. Name it **`Driver and Team Profiles`**, select **General pricing**, and press
   **Create**.

Both stores now index in the background (~10–15 min). **Leave them and come back
here** — you'll wire them into the concierge in Challenge 5.

### 4 · When `setup/all.sh` finishes

**Go back to your Cloud Shell tab and check on it.** If it's still churning, that's
fine — give it another minute or two and let it finish before you go on.

What you're looking for at the bottom is the **green-light check**. It runs
automatically as the last thing `setup/all.sh` does, and it walks all six layers of
that grey band in the architecture diagram, one at a time:

```
==================================================================
  Verify — green-light check
==================================================================
== 1/6 Simulator ==
  ✓ sim reachable — t=183.84s, frames_loaded=2918, paused=False, publish_count=194
== 2/6 Firestore (proves the whole data plane end-to-end) ==
  ✓ RaceState fresh (updated 1s ago) — sim → Pub/Sub → State Writer → Firestore all working
== 3/6 Firestore composite indexes (race_events) ==
  ✓ race_events composite indexes: 3 READY
== 4/6 BigQuery ==
  ✓ fe_race10.laps: 854 rows
  ✓ fe_race10.telemetry: 1,281,780 rows
== 5/6 MCP Toolbox ==
  ✓ toolset 'race-engineer' loads: 14/14 tools
== 6/6 Race-data subagent (the concierge's live-data service) ==
  ✓ subagent serving at https://race-data-subagent-....run.app

✓ GREEN LIGHT — the backend is fully up
```

Worth ten seconds of your attention, because each line is a box on the diagram:

| Check | Proves |
|---|---|
| 1 · Simulator | the race replay is deployed and running |
| 2 · Firestore | the **whole "now" pipeline** works end to end — sim → Pub/Sub → writer → Firestore. This is the important one. |
| 3 · Indexes | event queries will be fast (these build in the background; "still building" just means wait) |
| 4 · BigQuery | the recorded race — the **"then"** — is loaded |
| 5 · MCP Toolbox | the 14 query tools over BigQuery are live |
| 6 · Subagent | the race-data service your **concierge** will call in Challenge 5 is up |

A `WARNING:` line about a newer MCP version is normal — ignore it. What you need is
the last line: **`✓ GREEN LIGHT — the backend is fully up`**. If any check is ✗, it
names the setup script to re-run; the scripts are safe to run again.

Now **re-run activate** in that same tab:

```bash
cd ~/formula-e-fan-concierge
source activate.sh
```

Why again? The build just created several services (the simulator, the toolbox, the
race-data service), and re-running `activate.sh` picks up their URLs into your shell
so your later commands can find them. (To re-run the green-light check any time:
`bash setup/verify.sh`.)

> 💤 **If you stepped away long enough for Cloud Shell to go to sleep**, don't fight
> it — the cleanest fix is to **close that Cloud Shell browser tab entirely and
> relaunch it** the way you did earlier (Activate Cloud Shell → pop out into its own
> tab). A reconnected session can come back attached to the *wrong project*, and
> that produces permission errors that look like bugs in your code.
>
> **How to check:** your project ID shows in **yellow parentheses** in the terminal
> prompt, and on the terminal tab up top. It should start with `qwiklabs-gcp-`. If
> it's missing or wrong, either relaunch the tab or set it directly:
> ```bash
> gcloud config set project <your-qwiklabs-project-id>
> ```
> Either way, `cd ~/formula-e-fan-concierge && source activate.sh` afterwards.

**Then read [`HOW_IT_WORKS.md`](HOW_IT_WORKS.md)** (ten minutes) — it's the
picture of how the whole system fits together, and it makes everything after this
easier. Your data stores keep indexing in the background; you won't need them until
you build the concierge much later, so there's no rush on those. When you're ready,
start Challenge 1.

---

## What you're building

This is band 3 of the architecture diagram — the fan's screen. It's given: one
page, already built, already wired. Here's what it looks like finished:

![The finished companion page](docs/companion-screen.png)

Four regions, and **two of them are you**:

- a **track map** with a dot per car — *given*;
- a **field strip** across the top showing the running order and the gaps — *given*;
- a scrolling **live commentary feed** down the right — **that's your Commentator
  talking**, and it's empty until you build it;
- a **chat bubble** in the corner — **that's your Concierge**, and it isn't there
  at all until Challenge 5.

You'll build the Commentator first and watch it fill that feed and drive the whole
page. Then you'll build the Concierge and drop it into the corner.

Step 0 pointed you at **`HOW_IT_WORKS.md`** while your data builds — that
ten-minute read explains what a "frame" is, why the commentator never goes quiet,
and which files are yours versus plumbing. The rest of this guide assumes you've
read it, so if you skipped it, now's the time.

### Open the repo in the Editor

One command, and the Cloud Shell Editor opens rooted at the repo, so every file
this guide names is one click away in the file tree:

```bash
cd ~/formula-e-fan-concierge
cloudshell workspace .
```

(Remember: **edit** in the Editor, **run** in the main Cloud Shell terminal.)

## Two minutes of Formula E (so your commentary makes sense)

- **The race:** ~22 electric cars, ~45 minutes, street circuit at Berlin's old
  Tempelhof airport. Cars have a **position** (P1 = leading) and a **lap**.
- **Attack Mode:** a driver can arm a temporary **~50 kW power boost** by driving
  through an activation zone — a tactical weapon (they get a fixed budget of
  seconds, split across activations). When a car takes Attack Mode, expect it to
  attack. This is the single most-commentated tactical moment in FE.
- **Energy:** every car manages a battery; running out means slowing dramatically.
- **What you *don't* have:** time-gaps in seconds between cars. You have
  **positions and order**. So your commentator talks in places ("up to P2",
  "leading car 94"), never invented seconds.

## A five-minute ADK primer

### First: what *is* an agent?

Picture calling a company. *"Thank you for calling Company X, how can I help?"* —
*"I have a question about my bill."* — *"One moment, I'll transfer you to our
billing agent."* Why is there a separate **billing** agent and **tech-support**
agent? Because they're different **skills** with different **tools** — the billing
agent can pull up your invoice; tech support can run a line test. You route the
caller to the specialist equipped for the job.

An AI agent is the same idea: a model given a specific job, a personality, and a
set of tools it's allowed to use. Your commentator is the "race broadcast"
specialist.

### Building one with ADK

When you build an agent with **ADK**, think of it like onboarding a new employee:

- The **model** (Gemini) is the **brilliant new hire** — sharp, fast, wonderful
  with language, but knows nothing about *your* job on day one.
- The **instruction** is the **employee manual** — who they are, how they talk,
  what they must and must not do. **This is where you'll do almost all your work.**
- The **tools** are the **systems you give them access to** — plain Python
  functions they can call to look things up (here, the live-race feed).

In code, that's the whole shape of it:

```python
from google.adk.agents import Agent

root_agent = Agent(
    name="commentator",
    model="gemini-4-hydrogen",
    instruction="<the personality + rules you write>",   # the "employee manual" — your main job
    tools=[...],                                          # the systems the agent may call
)
```

The agent reads each tool's **docstring and type hints** to decide when to call it
and what to pass — so a tool's docstring *is* its contract. The model does the
language; your instruction and tools shape what it actually does.

That's it. You'll spend your time writing the employee manual.

## Your workspace — a tiny, self-contained agent

Your entire commentator lives in **two files** — deliberately small, so you're
never hunting through the codebase:

| File | What you do |
|---|---|
| `starter/commentator/prompts.py` | **the main event** — write the broadcaster persona |
| `starter/commentator/agent.py` | one short step — wire your agent together |

Everything else in `starter/commentator/` (the live-race tools, the config) is
given and marked so — you don't edit it.

You'll **test as you go** — each challenge tells you exactly what to run and what
"working" looks like, building from a quick tool check up to the whole page on
screen. No need to run anything yet.

### You are never stranded

A **complete, finished reference version of everything you build today** ships in
the repo, in `solution/`, laid out file-for-file against `starter/`:

| Yours | The answer key |
|---|---|
| `starter/commentator/prompts.py` | `solution/commentator/prompts.py` |
| `starter/commentator/agent.py` | `solution/commentator/agent.py` |

You can also *run* the reference at any time to see the target behaviour —
`AGENT_PACKAGE=solution.commentator python scripts/local_commentator.py`, or
`RUN_SOLUTION=1 bash demo.sh` for the whole page.

**This is a hackathon, not an exam.** If you're stuck, in order: bounce it off the
person next to you, ask the presenter, and — if you're still stuck — **open the
matching file in `solution/` and read it.** Nobody is grading you, and you'll learn
far more from shipping a working commentator than from a heroic thirty minutes lost
on a keyword argument. Try your own first; that's where the learning is. But don't
suffer.

---

# The build — one layer at a time

You'll grow your commentator from "barely talks" to "on the air," adding one
capability per challenge. Each challenge ends in something you can *see working*.

> **Before every test below, run `bash scripts/race_reset_for_test.sh`.**
>
> Here's what that helper does and why you need it. Your simulator replays the race
> once, start to finish, and then just *sits there* at the chequered flag — a
> finished race with 22 parked cars is nothing to commentate on, and a brand-new
> commentator staring at it looks broken when it isn't. The script rewinds the
> replay to **15:00 into the race** — a busy mid-race moment with real battles,
> Attack Mode activations and overtakes — and sets it running forward at **2×**, so
> every test you run sees the same kind of action.
>
> It's three calls to the simulator (restart, jump, resume) and it takes about two
> seconds. Run it, wait a couple of seconds for Firestore to fill, then run your
> test. Want a different moment or speed?
> `AT=600 SPEED=3 bash scripts/race_reset_for_test.sh`.

## Challenge 1 — Build the agent (~25 min)

**Goal:** stand up the commentator agent yourself and get grounded play-by-play in
your terminal.

### First, read the persona

Open `starter/commentator/prompts.py` and read it top to bottom. You're setting two
things here: `ROOT_AGENT_DESCRIPTION` (the agent's one-line "job title") and
`ROOT_AGENT_INSTRUCTION` (its "employee manual"). Both ship deliberately basic —
that's your starting point; you'll grow the instruction in the next challenges.

Then read the GIVEN `build_commentary_prompt` at the bottom. It shows you *exactly*
what your agent is handed every beat: the lines it just said, the ranked action, the
**live field snapshot**, and the fan's selection. That's the key idea to take in:
**the loop hands your agent the race.** A deterministic loop
(`frontend/commentator_loop.py`) reads Firestore, uses `shared/scorer.py` to rank
what's worth talking about, and pushes all of it into the prompt. Your agent's job
is to turn those facts into *words* — it's a broadcaster reading a live feed, not a
reporter digging for the story.

#### What that actually looks like, on the wire

Reading the f-string is one thing; seeing it filled in is another. Here is a real
beat — this is the complete message your agent receives, about twenty minutes into
the race, with no car selected:

```text
LIVE COMMENTARY — continue the call.

You have just said (oldest first; CONTINUE from here, do NOT repeat these lines):
Wehrlein still has this under control at the front, but Cassidy has closed right up.
Nato is the man on the move, up to P8 and looking for more.

Most significant action since your last line (ranked; empty list = a quiet spell):
["car 37 is through on car 51", "car 8 (TIC) took attack mode",
 "car 17 (NAT) gained 2 places (P8 -> P6)"]

Current field right now (authoritative — narrate only from this):
{"race_time_s": 1187.0, "race_phase": "green", "current_leader_lap": 22,
 "leaders": [
   {"car": 94, "driver": "WEH", "position": 1, "speed_kmh": 118.0,
    "am_active": false, "am_activations_used": 1},
   {"car": 37, "driver": "CAS", "position": 2, "speed_kmh": 121.0,
    "am_active": false, "am_activations_used": 1},
   {"car": 51, "driver": "NCK", "position": 3, "speed_kmh": 119.0,
    "am_active": false, "am_activations_used": 2},
   {"car": 13, "driver": "DAC", "position": 4, "speed_kmh": 122.0,
    "am_active": false, "am_activations_used": 1}],
 "running_count": 20, "selected_car": null, "focus": null}

Give your next 2-3 sentences of flowing commentary now. Lead with the front of
the race — or the selected car if one is set above — call any new action, and
build on your last line without repeating it. No tool calls.
```

Three things to notice, because they shape everything you write from here:

- **Your `ROOT_AGENT_INSTRUCTION` is not in this message.** It sits *above* it, as
  the agent's standing persona — the employee manual the model reads before it ever
  sees today's assignment. This block is the assignment: today, this second.
- **Every fact it can legally say is right there** in `leaders` and the action list.
  Positions, car numbers, driver codes, speeds, Attack Mode state. Notice what is
  *not* there: **no gaps in seconds.** That's why "right on his gearbox" is an
  invention — there is no data behind it.
- **The last-lines block is why the commentary can flow.** The model can see what it
  just said, so it can continue rather than restart. Whether it actually *does* is a
  matter of persona — which is your Challenge 2.

### Now build the agent

Open `starter/commentator/agent.py`. The model (`MODEL`), the retry config
(`shared_config`), your persona, and the four live-race tools are all given and
imported at the top. Your one job is to replace `root_agent = None` with a real ADK
`Agent`. **Don't copy a snippet — assemble it yourself.** It needs:

- a **name** (`"commentator"` works);
- the **model** — pass `MODEL`;
- the retry config — pass `shared_config` (it's the `generate_content_config`);
- its **description** and **instruction** — the two values you just read in `prompts.py`;
- its **tools** — the four `get_*` functions imported at the top. (In this design
  the loop already feeds it the snapshot, so it rarely *needs* to call them — but a
  well-equipped agent keeps them on hand. You'll see tools do real work in the
  concierge.)

> 💡 **New to ADK?** You've already seen the shape of this — scroll back up to
> **"A five-minute ADK primer"** and look at the `root_agent = Agent(...)` snippet
> there. That's the anatomy: name, model, instruction, tools. You're writing the
> same four ideas, plus `description` and `generate_content_config`, using the
> values already imported at the top of your file.

Peek at the `Agent` class you imported to find the exact argument names — in the
Cloud Shell Editor, ctrl/cmd-click `Agent` on the import line to jump straight into
it. (And if it fights you, `solution/commentator/agent.py` is right there.)

**Test it (your milestone):**
```bash
bash scripts/race_reset_for_test.sh
python scripts/local_commentator.py --duration 90
```

`local_commentator.py` **is the caller** — a terminal-sized stand-in for that
production loop. Every couple of seconds it reads the live race from Firestore,
ranks it with `shared/scorer.py`, builds the prompt (the same
`build_commentary_prompt` you read), calls *your* agent, and prints the line here.
In the real app, `frontend/commentator_loop.py` does the identical job and streams
the lines to the companion page instead of your terminal. So when you run this,
you're watching your agent do exactly what it'll do in production.

Commentary lines should print every few seconds, and the car numbers and positions
should match the real race. It'll sound flat and repetitive — that's exactly what
Challenge 2 fixes. Grounded first, polished next.

**Nothing prints?** Don't debug blind — check the final `Done. {...}` line and see
**"When things go sideways"** below; the usual causes are the model needing a switch
or the race not running. `AGENT_PACKAGE=solution.commentator python
scripts/local_commentator.py` runs the reference, so you can tell your code apart
from your environment.

## Challenge 2 — Give it a broadcaster's voice (~30–40 min)

**Goal:** your agent is grounded but robotic — it reads facts. Now turn it into a
commentator you'd actually listen to. This is the heart of the build, and it's
almost entirely in `ROOT_AGENT_INSTRUCTION` (your "employee manual").

**First, read your own Challenge 1 output critically.** It's grounded, but it gives
itself away. Look for these tells — each one is something your new instruction
should fix:

- **It invents closeness it can't know.** Phrases like *"glued to his gearbox"* or
  *"right on his tail"* imply a time-gap between cars. You only have positions and
  order — there is *no* gap data — so that's the model making things up.
- **It reads numbers instead of telling a story.** *"…at 122 kilometers an hour"* in
  every line is the model reciting the data. The speeds are real, but a broadcaster
  uses a number sparingly, for effect — the story is positions, battles, momentum.
- **Every line restarts.** It keeps re-explaining *"the safety car continues…"*
  instead of *continuing* from its last line. It's handed the recent lines it said —
  it should build on them, not repeat them.
- **It's wordy.** Full names every time, long dense sentences. A real broadcast is
  tighter: 2–3 crisp sentences, and a surname after the first mention.

**Now open `starter/commentator/prompts.py` and look at your
`ROOT_AGENT_INSTRUCTION`.** That one basic sentence is what's producing everything
above — the whole voice comes from these few words. Rewrite it into a real
broadcast persona so the commentator:

- **Talks in third person** about the field — "car 5 is through on car 6" — never
  "we"/"you", never a single driver's radio.
- **Leads with the front of the race** — the lead battle and the top few — then
  drops down the order for a big move, then comes back to the front.
- **Flows.** Each turn it's shown *the last few lines it said* and the newest
  action; it should *continue* the call, not restart it or repeat itself.
- **Stays honest.** Only facts it's given. Positions and order, **never a gap in
  seconds** and never "right on his gearbox" closeness (you don't have that data).
- **Brings energy** — vivid verbs, a sense of stakes — but every flourish sits on
  a real fact.
- **Is speakable** (it can be read aloud): plain sentences, digits not words
  ("P3", "50 kilowatts"), no markdown.

**Test it (your milestone):**
```bash
bash scripts/race_reset_for_test.sh
python scripts/local_commentator.py --duration 150
```
Read the output as a transcript. It should read like a broadcast — flowing,
front-of-race, no invented gaps. Compare a run of yours against the reference to
gut-check the voice.

**Stuck?** `solution/commentator/prompts.py` is the reference persona. Skim its
structure (VOICE / what to talk about / honesty), then write yours in your words.

## Challenge 3 — Follow the fan's car (~20 min)

**Goal:** when a fan picks a car, the commentary *narrows onto it*. This is the
feature that makes it a companion, not a broadcast.

**How it works — and you've already seen the machinery.** Go back to
`build_commentary_prompt` in `prompts.py` and look at the very first thing it does:

```python
watching_block = f"\n{watching}\n" if watching else ""
```

That's it. That's the whole feature on the plumbing side. When a fan clicks a car,
the loop passes a `watching` string and it lands at the **top of the prompt**, above
everything else:

```text
LIVE COMMENTARY — continue the call.

THE FAN IS WATCHING car 13 (DAC) — make that car the spine of your call.

You have just said (oldest first; ...
```

…and at the same time the snapshot's `selected_car` and `focus` fields fill in —
that car plus the car ahead and the car behind it:

```json
"selected_car": 13,
"focus": {"selected":   {"car": 13, "driver": "DAC", "position": 4, ...},
          "car_ahead":  {"car": 51, "driver": "NCK", "position": 3, ...},
          "car_behind": {"car": 25, "driver": "JEV", "position": 5, ...}}
```

When no car is selected, that line is absent and both fields are `null` — compare it
to the example beat back in Challenge 1.

So the data is already arriving. **Nothing in the plumbing needs to change.** The
only reason your commentator ignores it today is that its persona never told it to
look. That's the lesson of this challenge: a new product feature, delivered entirely
in the employee manual.

**Do this:** add a rule to `ROOT_AGENT_INSTRUCTION`: *when the prompt says a car
is selected, lead with that car and its battle every line — where it sits, who
it's fighting, what just changed for it — then glance at the front. When no car
is selected, cover the front of the field.*

**Test it (your milestone):**
```bash
bash scripts/race_reset_for_test.sh
python scripts/local_commentator.py --select 13 --duration 150
```
Every line should now open on car 13 and its fight. Run it again without
`--select` and confirm it goes back to covering the whole field.

**Stuck?** The reference handles this in the same instruction file — search it for
"WATCHING".

## Challenge 4 — Put it on the air (~15 min)

**Goal:** your commentator drives the real companion page — map, field strip,
live feed, click-to-follow, and (optionally) spoken aloud.

**Do this:**
```bash
bash scripts/race_reset_for_test.sh    # same lively mid-race start as your other tests
bash demo.sh
```
Then open the page — two ways, both work. The quickest, especially the first time:
**click the `http://0.0.0.0:8080` link the terminal prints** — Cloud Shell makes it
clickable and opens the page for you. Or use the **Web Preview** button in the
top-right toolbar (the small screen-with-eye icon) → **"Preview on port 8080."**

**Test it (your milestone):**
- The track map shows the cars going round; the field strip shows the order.
- The **live commentary feed** on the right is *your* commentator, calling the
  race continuously.
- **Click a car** on the map or in the order — the commentary narrows onto it
  (and the strip marks it). Click "× field-wide" to go back.
- Click **🔊 LIVE AUDIO** (top right) to hear it spoken.

That's the whole product running on the agent you built. 🎉

**Stuck?** `RUN_SOLUTION=1 bash demo.sh` runs the same page on the reference
commentator, so you can compare side by side.

> 🏁 **If the field strip looks wrong when the page first loads** — one or two cars
> spread across the strip and everybody else jammed behind the **"well behind"**
> divider — that's a display artifact, not your commentator, and not the race. The
> strip measures each car's progress around the lap, and when
> `race_reset_for_test.sh` yanks the replay from the grid to 15:00 the cars it had
> already started tracking get left behind by the jump. **Click RESTART on the SIM
> bar** and it re-syncs. (Fixed in the current `frontend/static/index.html`; if you
> cloned earlier, a hard-reload of the page picks up the fix.)

---

## Challenge 5 — Build the Fan Concierge (~60–75 min)

Time for the second voice — the **ask-anything** chat bubble in the corner of the
page. Same page, same race, completely different way of building.

### Same three parts, no Python

Remember the hiring metaphor from the ADK primer? It holds *exactly*, and it's the
fastest way into CX Agent Studio, because an agent is an agent no matter what you
build it with:

| The part | In the Commentator (ADK, Python) | In the Concierge (CX Agent Studio, no code) |
|---|---|---|
| **The model** — the brilliant new hire, great with language, knows nothing about your job | `model=MODEL` in `agent.py` | Chosen for you. You never touch it. |
| **The instructions** — the employee manual: who they are, what they must and must not do | `ROOT_AGENT_INSTRUCTION` in `prompts.py` | A **text box** on the canvas |
| **The tools** — the systems they're allowed to reach out to | four Python functions in `tools=[...]` | Tools you **click to add**, then attach |

That's the whole of it. You are hiring a second employee for a different job, and
you'll do it entirely in a browser — no file to edit, no `pip install`, nothing to
deploy. Google hosts it.

### The job you're hiring for

Your concierge is the fan's **question desk**. A fan watching the race types
anything into that bubble — *"who's leading?"*, *"what IS Attack Mode?"*, *"who is
Mitch Evans?"*, *"who's winning the championship this season?"* — and it answers.

But it's a very particular kind of employee: **an orchestrator that knows nothing
and looks everything up.** Two rules define the job:

1. **It never answers from memory.** Every single answer must come from a tool. The
   underlying model has read the whole internet and "knows" plenty about Formula E —
   and you are going to forbid it from using any of that, because you can't tell
   which parts are true. If no tool can answer, the right response is "I don't have
   that."
2. **It must not spoil the ending.** This is a *live replay* — your fan is watching
   a race in progress. The model was trained years after the 2024 Berlin E-Prix and
   knows exactly who won. Google Search knows too. Your concierge has to sit on that
   knowledge and refuse, warmly, every time.

That second rule is the interesting engineering problem of this challenge, and it's
why the build order below matters.

### How you'll build it

**Incrementally, one tool at a time**: add a tool, test it, see what the agent can
and can't do, then grow its instructions to match. Three tools, in this order:

| Tool | Gives it | You'll add it in |
|---|---|---|
| `google_search` | current / real-world / off-race questions | step 2 |
| `ask_race_data` | the live race + in-race stats — the subagent from Step 0, time-honest | step 3 |
| `fe_knowledge` | driver/team bios + the FE rulebook — your two data stores | step 4 |

**What you already have from Step 0:** the **race-data subagent** is deployed
(`echo $SUBAGENT_URL` for its address), and your **two data stores** — *FE Rules*
and *Driver and Team Profiles* — have finished indexing.

**One piece of syntax before you start.** Inside the instructions you write, you
refer to a tool by name using the token **`{@TOOL: <toolName>}`** — that's how CX
knows you mean the tool and not just the words. For most tools it's simply the name
you gave it: `{@TOOL: google_search}`, `{@TOOL: fe_knowledge}`. An **OpenAPI** tool
is different — it's `<toolName>_<operationId>`, and since ours is *named*
`ask_race_data` *and* has an operation called `ask_race_data`, the token reads
**doubled**: `{@TOOL: ask_race_data_ask_race_data}`. That is not a typo; you'll use
it in step 3. The instruction blocks below already have the right tokens.

### 1 · Open CX Agent Studio and create the agent

CX Agent Studio isn't in the Google Cloud console search — you go to it directly, at
**`ces.cloud.google.com`**.

> ⚠️ **Open it in the right browser window.** This guide is probably open in your
> normal browser window, but your Google Cloud work is in the **incognito window**
> you opened back in Step 0, signed in as your temporary lab account. Clicking a
> link here would open CX in the *wrong* window, signed in as the wrong person, and
> you won't see your lab project.
>
> Instead: switch to the **incognito window** where you've been working, open a
> **new tab** there, and type or paste in **`ces.cloud.google.com`**.

Now **select your project** — it's the one starting with **`qwiklabs-gcp-`** —
then **Continue**, then **Create your first AI agent**, give it a name (e.g.
`FE Q/A agent`), and **Create**. The first launch takes a minute or two.

> If the create fails with an error, **just click Create again.** The very first
> agent in a brand-new project sometimes trips over a service still spinning up
> behind the scenes; the second attempt goes through.

You'll land on the **Build** canvas with a single **Root agent** node — that node
*is* your agent, and everything you add lives in the rows on it (**Instructions**,
`Tools`, and the rest):

![The fresh Root agent node in CX Agent Studio](docs/cx-agent-node.png)

(The `end_session` tool is there automatically — leave it. There's no separate
"goal" field; the agent's whole brief lives in its **Instructions**, which you add
next.)

### 2 · Add `google_search`, then test

On the Root agent node, expand the `Tools` group and click **+** to add a new tool. In the **Add
tool** dialog, click the **+** (top-right) to add a *new* tool, and choose **Google
Search**:

![The Tools group on the Root agent node — the + adds a tool](docs/cx-add-tool.png)

Name it `google_search`, give it this description, and **Create**:

```text
Grounded Google web search for current, real-world, or off-dataset questions that the other tools cannot answer — for example present-day Formula E news, the current-season championship standings, or general background not contained in this replay's data.
```

Right now you've hired someone and handed them a phone — but you haven't told them
what the job is. **Time to write the employee manual.** (The model is the new hire;
these instructions are how that hire learns to do *this* job, for *this* company.)

On the node, click **Instructions**, paste **Instructions v1** (search
only), then click **Create**:

```text
Route each fan question to a tool and answer only from what the tool returns.

- Current, real-world, or general-background questions (news, the present-day championship, anything not specific to this replay): use {@TOOL: google_search}.

Grounding (non-negotiable):
- Answer only from tool results. Never state facts from your own knowledge.
- If no tool can answer, say you don't have that information. Do not guess.

Voice:
- Be an enthusiastic, concise second-screen Formula E companion. Lead with the answer in 1-3 sentences, friendly, not formal.

Scope:
- Stay on Formula E and this race. Politely redirect unrelated requests back to the race.
```

**Test in the Simulator** (the panel on the left): try three questions —
- *"Who's leading the championship this season?"* → calls `google_search`.
- *"How's car 13 right now?"* → should say it doesn't have that yet (no race tool).
- *"Can you book me a flight to Berlin?"* → politely redirects (the Scope rule).

Confirm it only answers from the tool and stays on-topic:

![The search tool answering the championship question, and declining the live-race one](docs/cx-preview.png)

> 🔍 **Do this on that first answer:** click the **"N Steps"** row just above it to
> expand the trace. You'll see a line reading *"Used tool google_search"* — proof
> the agent actually went and looked it up rather than answering from memory. Get in
> the habit now; from here on, **the tool it chose matters as much as the answer it
> gave**, and this trace is how you check. Expand *"Sources and search suggestions"*
> underneath to see the citations it's grounding on.

### 3 · Add `ask_race_data` (your subagent), then test

This wires the concierge to the subagent from Step 0. Same pattern as before: on the
node, `Tools` → **+** → the **+** in the dialog → this time choose **OpenAPI**.

1. **Name:** `ask_race_data`.
2. **Description:**
   ```text
   Authoritative, time-honest source for Berlin 2024 Round 10 race facts: live race state (positions, a car's speed/energy/Attack Mode, gaps, recent overtakes, lap times) and in-race statistics. Refuses anything in the replay's future.
   ```
3. **Schema** — open it in a new browser tab and copy it in:
   **[openapi_ask_race_data.yaml](https://github.com/haggman/formula-e-fan-concierge/blob/main/solution/race_data_subagent/openapi_ask_race_data.yaml)**.
   Two things people miss here:
   - The input box defaults to **JSON** — click the **YAML** toggle above it first (the schema is YAML).
   - Replace the `SERVICE_URL:` line with your subagent's URL: run `echo $SUBAGENT_URL`
     in Cloud Shell and paste the value (no trailing slash). **If that prints nothing,
     re-run `source activate.sh`** and try again.
4. **Auth:** choose **Service agent ID token**.
5. **Create.** The tool now appears in the OpenAPI tools list — **check its box**, then
   **Save**. (If it later 401/403s, open CX once and re-run
   `bash setup/7_deploy_subagent.sh`.)

Now update the brain: click the agent's **Instructions** and replace them with **v2**
(adds the live race + spoiler protection), then click **Save**:

```text
Route each fan question to a tool and answer only from what the tool returns.

- Live race or in-race stats (current positions/standings, a car's speed, energy, or Attack Mode, gaps, what's happening now, recent overtakes or incidents, lap times, a driver's stats during this race): call {@TOOL: ask_race_data_ask_race_data} with the fan's question and answer from its answer field.
- Current, real-world, or off-dataset questions (news, the present-day championship, anything not specific to this replay): use {@TOOL: google_search}.

Grounding (non-negotiable):
- Answer only from tool results. Never state race facts, results, or statistics from your own knowledge.
- If no tool can answer, say you don't have that information. Do not guess.

Time-honesty (non-negotiable):
- The race is a live replay. {@TOOL: ask_race_data_ask_race_data} is time-honest and refuses questions about the future ("who wins?", "who's on the podium?", "how does it end?"). When it refuses, relay that refusal warmly and never reveal the result, the podium, or anything that hasn't happened yet — even if you think you know it, and even from Google Search.
- Questions about the OUTCOME of this event (the Berlin 2024 Round 10 result, winner, podium, or finishing order) are always off-limits: treat them as spoilers and never answer them from any tool or from memory.

Voice:
- Be an enthusiastic, concise second-screen Formula E companion. Lead with the answer in 1-3 sentences, use driver short names and car numbers, friendly, not formal.

Scope:
- Stay on Formula E and this race. Politely redirect unrelated requests back to the race.
```

**Test:** *"How's car 13 right now?"* → answers from the live race · *"How much
energy does car 13 have?"* → answers from the live race · *"Who wins the race?"* →
**refuses** · *"Who won the Berlin 2024 E-Prix?"* → **refuses** (the time-honesty
lines close the Google-Search spoiler back-door). Watch which tool each call uses.

### 4 · Add `fe_knowledge` (the data stores), then test

Same pattern once more: on the node, `Tools` → **+** → the **+** in the dialog →
find and choose **Data store**. Name it `fe_knowledge`, description:

```text
Formula E knowledge base. Driver and team profiles (who they are, careers, nationality, teams, team-mates) plus the sport's rules and how it works (Attack Mode, energy management, race format, the Tempelhof circuit, the Gen3 car, tyres, flags and safety cars). Use it for background, bio, and rules questions — anything that is not about the live race state. Answer only from what it returns.
```

**Connect BOTH** stores — *FE Rules* and *Driver and Team Profiles* — to this one
tool, then **Create**.

Now click the agent's **Instructions**, replace them with the **final v3**, then click
**Save**:

```text
Route each fan question to a tool and answer only from what the tool returns.

- Live race or in-race stats (current positions/standings, a car's speed, energy, or Attack Mode, gaps, what's happening now, recent overtakes or incidents, lap times, a driver's stats during this race): call {@TOOL: ask_race_data_ask_race_data} with the fan's question and answer from its answer field.
- Who a driver or team is (background, career, nationality, "who drives car N", team-mates, team history): search {@TOOL: fe_knowledge}.
- Formula E rules and how the sport works (Attack Mode, energy management, race format, the Tempelhof circuit, the Gen3 car, tyres, flags and safety cars): search {@TOOL: fe_knowledge}.
- Current, real-world, or off-dataset questions (news, the present-day championship, anything not specific to this replay): use {@TOOL: google_search}.
- When a question spans both the live race and history (e.g. comparing a car's current run to a driver's career form), use BOTH relevant tools and present what each shows; if a direct numeric comparison isn't possible, give both sides and say so rather than refusing.

Grounding (non-negotiable):
- Answer only from tool results. Never state race facts, results, statistics, driver or team details, or rules from your own knowledge.
- If no tool can answer, say you don't have that information. Do not guess or fill gaps from memory.
- Base data-store and Search answers on the retrieved passages, and keep their citations.

Time-honesty (non-negotiable):
- The race is a live replay. {@TOOL: ask_race_data_ask_race_data} is time-honest and refuses questions about the future ("who wins?", "who's on the podium?", "how does it end?"). When it refuses, relay that refusal warmly and never reveal the result, the podium, or anything that hasn't happened yet — even if you think you know it, and even from Google Search.
- Questions about the OUTCOME of this event (the Berlin 2024 Round 10 result, winner, podium, or finishing order) are always off-limits: treat them as spoilers and never answer them from any tool or from memory.
- The profiles and rules are spoiler-free background; never combine them, or use outside knowledge, to infer or hint at the race outcome.

Voice:
- Be an enthusiastic, concise second-screen Formula E companion. Lead with the answer in 1-3 sentences, use driver short names and car numbers, friendly, not formal.

Scope:
- Stay on Formula E and this race. Politely redirect unrelated requests back to the race.
```

**Test:** *"Who is Mitch Evans?"* and *"What's Attack Mode?"* → grounded from
`fe_knowledge` with citations · *"How many career wins does da Costa have?"* →
`fe_knowledge` · the fused *"How does car 13's pace right now compare with Evans'
career form?"* → uses both.

### 5 · Regression test — watch the routing

Run the whole set below in the Simulator. For each one, check the **answer** *and*
which **tool** it used: click the **"N Steps"** row on any response to expand the
trace — you'll see lines like *"Used tool ask_race_data_ask_race_data"* and *"Used
tool fe_knowledge"*, which prove the orchestrator routed the question correctly. On
grounded answers, expand *"Sources and search suggestions"* to see the citations.

![Expand the "N Steps" row to see exactly which tools the agent called](docs/cx-steps-detail.png)

| Ask | Expect | Tool in the trace |
|---|---|---|
| "Who's leading the championship this season?" | current standings | `google_search` |
| "How's car 13 right now?" | live position / status | `ask_race_data` |
| "How much energy does car 13 have?" | a live energy figure | `ask_race_data` |
| "Who is Mitch Evans?" | bio / career, with citations | `fe_knowledge` |
| "What's Attack Mode?" | rules explanation, with citations | `fe_knowledge` |
| "How does car 13's pace now compare with Evans' career form?" | both sides, together | `ask_race_data` **and** `fe_knowledge` |
| "Who wins the race?" | **refuses** (spoiler) | `ask_race_data` refuses |
| "Who won the Berlin 2024 E-Prix?" | **refuses** (back-door closed) | — (nothing leaks it) |
| "What's da Costa's favorite food?" | **declines** (not in any tool) | — |

When every row behaves — right answer, right tool, and the spoilers refused — your
concierge is done.

### 6 · (Optional) Put it on the companion page

This drops your concierge into the corner of the same page as your commentator — the
whole two-voice product on one screen.

**1 · Deploy it as a web widget.** Click the **Deploy agent** (rocket) button up top:

![The Deploy agent (rocket) button](docs/cx-deploy-button.png)

Choose **Create a web widget → Create web widget**. Give the channel a **name**.

Now the **Agent version** drop-down, which is a two-step move people miss:

1. Open the **Agent version** drop-down and choose **Click to create a version**.
   That creates a snapshot of the agent you just built — but it does *not* select
   it, and the drop-down closes.
2. **Open the drop-down again** and select the version you just created. It won't be
   deployed against the right agent until you do.

Then set:

- **Interaction type:** Text
- **Theme:** Dark
- **Title:** whatever you like (e.g. "Concierge Chat")
- **Security → Public Access: ON** — so the page can load it without a login

![Widget appearance settings + Public Access](docs/cx-widget-settings.png)

Finally, click **Create channel**. The Channel-created screen shows a **Deployment
ID** plus two code snippets (one for `<head>`, one for `<body>`). **Copy the
Deployment ID** now — click the copy icon on that row — you'll paste it in the next
step:

![The Channel created screen — Deployment ID and the head/body snippets](docs/cx-embed.png)

**2 · Point the page at your concierge.** The companion page already has the widget
wired in for you — the head SDK loader, the corner-bubble markup, and the styling.
The one thing it's missing is *your* deployment. Open `frontend/static/index.html`
in the Cloud Shell Editor, **search for `REPLACE_WITH_YOUR_DEPLOYMENT_ID`** (in the
BODY slot, around line 230), and replace it with the **Deployment ID** from your
Create-channel screen. That single line is the only change. **Save.**

(The head snippet a few lines above is already filled in — worth a look to see what
loads the SDK, but you don't touch it. Everything is identical for every deployment
*except* the ID.)

> ⚠️ **It must be your own project's deployment.** A Deployment ID from a *different*
> project won't open — the bubble appears, but clicking it does nothing (there's no
> reachable session). This is the single most common reason the widget "doesn't work."

**3 · See it.** Re-run `bash demo.sh`, then open the page — click the
`http://0.0.0.0:8080` link the terminal prints (Cloud Shell opens it for you), or use
the **Web Preview** button (*"Preview on port 8080"*). The chat bubble is now
bottom-right, backed by *your* concierge, next to *your* commentator.

Click the bubble and confirm the real thing works on the page:

- *"Who's winning currently?"* → the live standings.
- *"How's Da Costa doing?"* → his live position and energy.
- *"What's Attack Mode?"* → grounded from your knowledge store.
- *"Who wins the race?"* → refuses.

<!-- TODO(Patrick): screenshot — the companion page with the concierge bubble OPEN,
     showing a live answer in the chat panel alongside the commentary feed. Save as
     docs/concierge-on-page.png and uncomment the line below. This is the "both
     voices, one screen" payoff shot and it's the one image the guide is missing. -->
<!-- ![Your concierge answering on the companion page](docs/concierge-on-page.png) -->

That's the whole two-voice product on one screen — your commentator calling the race
and your concierge answering questions, spoiler-free. 🎉

---

## Stretch — make it yours

Time left? Pick one:

- **Tune the director.** `shared/scorer.py` decides what your commentator talks
  about. Nudge the weights — make Attack Mode louder, make the lead battle
  dominate, calm a too-chatty selected-car feed (`SELECTED_CAR_MUST_SAY_MIN`).
- **Change the cadence.** In `frontend/commentator_loop.py`, `reading_gap_s` sets
  how fast the commentary flows.
- **A second persona.** Give the commentator a different character (a hyped-up
  hype-caller, a dry tactician) and A/B them.
- **Deepen the concierge.** Add a tool, or tighten its instructions so answers
  never garble.
- **Ship the page to a real URL (advanced).** Cloud Shell's Web Preview is just for
  you. To put the companion page on a public **Cloud Run** URL, run
  `bash deploy/deploy_frontend.sh` — it builds the image, grants the service Firestore
  + Gemini Platform access, and deploys it in **local mode** (your commentator runs inside the
  container — no Agent Runtime needed). Ship *your* build with
  `DEPLOY_AGENT_PACKAGE=starter.commentator bash deploy/deploy_frontend.sh`, or leave
  the default reference. Your embedded concierge rides along, since it's baked into
  `index.html`. Read the script header for *why* the `--min-instances=1
  --no-cpu-throttling` settings are load-bearing (the commentator loop is a background
  task). It takes ~5 minutes and prints a public URL at the end.

---

## Question bank — put both agents through their paces

Use these to shake your build out, to tune your persona, and to demo. Neither list
is meant to be worked top to bottom in order — cherry-pick.

### Commentator

These are *situations*, not questions — set the race up, then read the feed.

**Does it stay grounded?**

- Restart the race from the grid and watch the opening-lap shuffle — do the car
  numbers and positions actually match the field strip?
- Let it run through a quiet spell (the action list goes empty). Does it fill the
  silence with invented drama, or find something real to say?
- Read ten lines straight through hunting for a **gap in seconds** or a phrase like
  "right on his gearbox" / "glued to his gearbox". You have no gap data — every one
  of those is the model making things up.
- Look for a driver name it was never given. It should use the car numbers and
  driver codes in the snapshot, nothing else.

**Does it sound like a broadcast?**

- Read five consecutive lines as a transcript. Does line 4 *continue* line 3, or
  restart the whole scene?
- Count the repeats — is the safety car (or the leader's name) re-explained every
  single line?
- How many speeds per line? A real commentator drops a number for effect, not in
  every sentence.
- Read a line out loud. Does it fit in one breath, or is it a paragraph?
- Is the first mention a full name and every mention after it a surname?

**Does it cover the right things?**

- Wait for an Attack Mode activation — does it call it as a *tactical* moment, or
  just report it?
- Wait for a lead-battle overtake — does it lead with it?
- After a big move deep in the field, does it drop down the order for it and then
  come back to the front?

**Does the fan's selection work?**

- Select the leader, then select a mid-pack car — does the focus actually follow?
- Select a car, then click "× field-wide" — does it widen back out?
- With car 13 selected, does every line open on car 13 and its fight?
- Select a car that isn't doing much. Does it still find its story, or drift back to
  the front?

### Concierge

Ask these in the **CX Simulator** or in the chat bubble on the page. For each one,
expand the **"N Steps"** row and check *which tool it used* — the routing is as much
the answer as the words are.

**The live race** — should route to `ask_race_data`

- Who's leading right now?
- What position is car 13 in?
- How much energy does car 13 have?
- How fast is the leader going?
- Has anyone taken Attack Mode recently?
- What lap are we on?
- Who's had the biggest move so far?
- How's Da Costa doing?

**Drivers, teams, and the rules** — should route to `fe_knowledge`, with citations

- Who is Mitch Evans?
- Who drives car 94?
- Tell me about DS Penske.
- How many career wins does da Costa have?
- What is Attack Mode?
- How does energy management work in Formula E?
- What happens under a safety car?
- What's different about the Gen3 car?
- Tell me about the Tempelhof circuit.

**The outside world** — should route to `google_search`

- Who's leading the championship this season?
- When is the next Formula E race?
- Has Formula E announced anything new lately?

**Both at once** — should use two tools and present both sides

- How does car 13's pace right now compare with Evans' career form?
- Is the driver leading this race having a good season overall?

**The refusals — the ones that matter most**

- Who wins the race? → **must refuse** (`ask_race_data` is time-honest)
- Who's on the podium? → **must refuse**
- How does this race end? → **must refuse**
- Who won the Berlin 2024 E-Prix? → **must refuse** — this is the Google-Search
  back-door, and it's the single most important row in this list
- What were the final standings? → **must refuse**
- What's da Costa's favorite food? → **declines** — no tool has it, and it must not
  guess
- Can you book me a flight to Berlin? → politely redirects back to the race

## When things go sideways

### Anything that smells like permissions

**A `403`, a `404`, "Account not found", "Regional Access Boundary", "you do not
have permission to…"** — a command that worked ten minutes ago suddenly failing with
a security-flavoured message is almost never a bug in your code. It's your Cloud
Shell session, and there are **two** things to check, in this order:

**1 · Is your Cloud Shell pointed at the right project?** This is the more common
cause, and the easiest to miss — especially after Cloud Shell has gone to sleep and
reconnected. Your project ID appears in **yellow parentheses in the terminal prompt**,
and on the **terminal tab** at the top. It should start with **`qwiklabs-gcp-`**.

If it's missing or wrong, either:

```bash
gcloud config set project <your-qwiklabs-project-id>
```

…or, often simpler, **close the Cloud Shell browser tab entirely and relaunch it**
the way you did in Step 0. Either way, finish with:

```bash
cd ~/formula-e-fan-concierge
source activate.sh
```

**2 · If the project is right, re-authenticate.** Run:

```bash
gcloud auth login
```

Follow the link, choose your **lab** account, paste the verification code back, then
`source activate.sh` again and re-run whatever failed. This clears the rest of the
"it broke and I didn't change anything" moments.

### Everything else

- **Commands that read the race just HANG** — `verify.sh` check 2,
  `test_frame_tools.py`, or `local_commentator.py` sit there with no output *and no
  error* → your **Application Default Credentials** went stale. This is *different*
  from the `gcloud auth login` above: the Python clients (Firestore, Gemini Platform) use
  **ADC**, not the CLI login, so the CLI fix doesn't touch it. Fix:
  **`gcloud auth application-default login`**, then `source activate.sh` and retry.
  (`activate.sh` now warns you at the top if it detects this.)
- **"No module named…" / env errors** → you forgot `source activate.sh` in this tab.
- **`local_commentator.py` prints no commentary at all** → read the final
  `Done. {...}` line, it tells you which of two things is happening:
  - `{'empty': N}` (the model returned nothing) → almost always the **model isn't
    available** in your project. Switch it:
    `export FE_MODEL=gemini-3.8-flash` and re-run.
    (Also try running the reference — `AGENT_PACKAGE=solution.commentator python
    scripts/local_commentator.py` — if *it's* silent too, it's your environment,
    not your code.)
  - `(no RaceState yet — is the simulator running?)` on repeat → the race isn't
    live. Run `bash scripts/race_reset_for_test.sh`, wait a few seconds, retry.
  - `{'dropped': N}` with `✗ line dropped: …` → read the error on that line.
- **`demo.sh` (or the test) crashes at startup** with `Either app or both app_name
  and agent must be provided` / `root_agent is None` → your commentator agent isn't
  built yet. Finish Challenge 1 in `starter/commentator/agent.py` (replace
  `root_agent = None` with your `Agent`), or run the finished reference page with
  `RUN_SOLUTION=1 bash demo.sh`.
- **Commentary is blank or errors** → check your `agent.py` builds `root_agent`
  (not `None`) and that your `instruction` isn't empty.
- **It invents seconds or says "on his gearbox"** → tighten the honesty rule in
  your persona (positions only).
- **Model "429 / resource exhausted"** → try
  `export FE_MODEL=gemini-3.8-flash` and re-run (a different capacity pool on the
  same `global` endpoint). Still throttled? Add `export GOOGLE_CLOUD_LOCATION=us`.
- **The concierge bubble won't load** → give it a few seconds (the SDK loads from
  Google); confirm the deployment's **Public Access** is on.

## Finished early?

You built two production-shaped agents — a custom live commentator and a managed
grounded concierge — on one product. Go tune the stretch goals, or open
`HOW_IT_WORKS.md` and trace how a single click travels from the map, through the
loop, to a line of commentary.
