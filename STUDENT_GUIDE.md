# Build the Formula E Race-Day Companion

You're a developer today, and you're going to build the AI that brings a live race
to life for fans. By the end you'll have **two voices** running on a real
second-screen app over the 2024 Berlin E-Prix — and you'll build each one with a
different Google technology:

1. **An AI Commentator** — an agent you write in **Python** with **Google's Agent
   Development Kit (ADK)** and a **Gemini** model. It calls the race play-by-play
   and follows whichever car the fan is watching.
2. **A Fan Concierge** — a low-code chat bot you build in **CX Agent Studio**
   (Google's Conversational Agents console). It answers anything a fan asks,
   grounded in real data and without spoilers.

So: **ADK in code** for the commentator, **CX Agent Studio, low-code** for the
concierge. Everything the two voices sit on top of — the live race feed, the track
map, the data plumbing — is already running for you. **You build the voices.**

The plan: spend roughly the first two-thirds of your time on the **Commentator**
(it's the meaty, hands-on ADK build), then the rest on the **Concierge**.

---

## STEP 0 — Get into your lab, then start your data building

Your application's data takes **15–20 minutes** to be ready, so the very first
thing you do is kick it off — then it's done by the time you need it. Don't worry
about understanding every piece yet; this step is just prep. Think of it this way:
you're **setting up the data your two voices will read.** The commentator needs a
live race feed (Firestore + BigQuery); the concierge needs two knowledge stores.
You'll start *both* now.

### 1 · Get into your lab environment

Follow the presenter's screen to log into **Qwiklabs** and **Start** the lab.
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
buttons up top toggle the terminal panel on and off and open the Editor:

![Toggle the terminal panel on and off](docs/toggle-terminal.png)

> ⚠️ **One gotcha worth knowing:** the small terminal *inside* the Cloud Shell
> **Editor** view can be flaky. Do your command-line work in the **main Cloud Shell
> terminal**, and use the **Editor** just for editing files. With Cloud Shell popped
> out in its own tab, flipping between the terminal and the editor is easy.

Now, in the terminal:

1. **Authenticate first, before anything else.** Run:
   ```bash
   gcloud auth login
   ```
   Follow the link, choose your **lab** account, and paste the verification code
   back. Doing this up front heads off a common Cloud Shell error where commands
   fail with a **`Regional Access Boundary`** / **`404 … account not found`**
   message. (If you ever hit that error later, this is the fix — just run
   `gcloud auth login` again and re-`source activate.sh`.)
2. Clone the repo and enter it (the presenter has the URL on the board):
   ```bash
   git clone https://github.com/haggman/formula-e-fan-concierge
   cd formula-e-fan-concierge
   ```
3. Set up your environment, then kick off the build:
   ```bash
   source activate.sh
   bash setup/all.sh
   ```
   `setup/all.sh` stands up your **entire backend** and takes **~20 minutes**: the
   live race feed your **commentator** reads — Firestore ("now") + BigQuery
   ("then") — *and* the **race-data service** your **concierge** will call later
   (pre-built for you; you never edit it). It finishes by running a green-light
   check across every layer. **Leave this tab running and move on to the next
   step** — you'll come back when it's done. (`source activate.sh` is the one
   command you run in *every* new Cloud Shell tab; if anything ever complains about
   a missing module or environment, that's the fix.)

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
prompted). Go to **Data Stores → Create Data Store** and make
**two** stores:

**Store 1 — FE Rules**

1. Source: **Cloud Storage**. Kind of data: **Unstructured documents**. Sync frequency: **One time**.
2. For the folder, enter: `class-demo/formula-e/grounding/rules`
3. Parser: choose **Layout Parser** — these are the FIA rulebook PDFs, and layout
   parsing preserves their section/clause structure so answers stay precise. Turn
   on **table annotations**, **image annotations**, and **Include ancestor headings
   in chunks**.
4. Name it **`FE Rules`** and click **Create**.

**Store 2 — Driver & Team Profiles**

5. **Create Data Store** again → **Cloud Storage** / **Unstructured documents** / **One time**.
6. For the folder, enter: `class-demo/formula-e/grounding/profiles`
7. Parser: leave the **default** — these are plain-text files, so no Layout Parser needed.
8. Name it **`Driver and Team Profiles`** and click **Create**.

Both stores now index in the background (~10–15 min). **Leave them and come back
here** — you'll wire them into the concierge in Challenge 5.

### 4 · When `setup/all.sh` finishes

First, **make sure it's actually done.** If you got back here and the Cloud Shell
tab is still churning, that's fine — just give it another minute or two and let it
finish before you go on.

When it completes it ends with a **green-light check** across all six layers. You
want **"✓ GREEN LIGHT — the backend is fully up"** (and "RaceState fresh" in check
2) — that means the race is replaying and every service is deployed.

Now **re-run activate** in that same tab:

```bash
source activate.sh
```

Why again? The build just created several services (the simulator, the toolbox, the
race-data service), and re-running `activate.sh` picks up their URLs into your shell
so your later commands can find them. (To re-run the green-light check any time:
`bash setup/verify.sh`.)

**Then read [`HOW_IT_WORKS.md`](HOW_IT_WORKS.md)** (ten minutes) — it's the
picture of how the whole system fits together, and it makes everything after this
easier. Your data stores keep indexing in the background; you won't need them until
you build the concierge much later, so there's no rush on those. When you're ready,
start Challenge 1.

---

## What you're building

The finished product is one page with three regions and a chat bubble:

- a **track map** with a dot per car,
- a **field strip** across the top showing the running order and the gaps,
- a scrolling **live commentary feed** — that's your Commentator talking,
- and a **chat bubble** in the corner — that's your Concierge.

You'll build the Commentator first and watch it drive that whole page. Then
you'll build the Concierge and drop it into the corner.

Step 0 pointed you at **`HOW_IT_WORKS.md`** while your data builds — that
ten-minute read explains what a "frame" is, why the commentator never goes quiet,
and which files are yours versus plumbing. The rest of this guide assumes you've
read it, so if you skipped it, now's the time.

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
    model="gemini-3.5-flash",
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

And you're never stranded: a **finished reference agent** ships alongside yours, so
at any point you can run the solution to see the target or read its persona in
`solution/commentator/prompts.py`. Each challenge points you to it when it's handy
— but try your own first; that's where the learning is.

---

# The build — one layer at a time

You'll grow your commentator from "barely talks" to "on the air," adding one
capability per challenge. Each challenge ends in something you can *see working*.

> **Before every test below, run `bash scripts/race_reset_for_test.sh`.** The
> replay plays once and then just sits at the finished race — not much to commentate
> on. This helper rewinds it to a busy mid-race moment (15:00) and runs it forward
> at 2×, so every test sees real action. Run it, give it a couple of seconds, then
> run the test.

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

Peek at the `Agent` class you imported to find the exact argument names.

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

**How it works:** when a car is selected, the loop tells your agent by putting a
line in the prompt — *"THE FAN IS WATCHING car 13"* — and includes a **focus
block** (that car plus its nearest rivals). Your persona just has to *use* it.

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
Then open the page with the **Web Preview** button in Cloud Shell — it's in the
top-right toolbar (the small screen-with-eye icon); click it and choose **"Preview on
port 8080."** First time through, don't click the `http://0.0.0.0:8080` link the
terminal prints — that's the server's internal bind address and won't open in your
browser. Web Preview is the way in.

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

---

## Challenge 5 — Build the Fan Concierge (~60–75 min)

The second voice — the **ask-anything** chat bubble. This one is **low-code**: you
build it in **CX Agent Studio**, not in Python. It's an **orchestrator**: it answers
every fan question by routing it to a grounded tool — never from its own memory —
and it **refuses spoilers**.

You'll build it **incrementally**: add one tool, test it, watch how the agent
behaves, then grow its instructions to match. That's the whole lesson — you *see*
the orchestrator gain each capability. Three tools, in this order:

| Tool | For |
|---|---|
| `google_search` | current / real-world / off-race questions |
| `ask_race_data` | the live race + in-race stats (your subagent), time-honest |
| `fe_knowledge` | driver/team bios + FE rules (the two data stores from Step 0) |

**What you already have from Step 0:** the **race-data subagent** is deployed
(`echo $SUBAGENT_URL` for its address), and your **two data stores** — *FE Rules*
and *Driver and Team Profiles* — have finished indexing.

**How you'll name a tool in the instructions:** you point the agent at a tool with
the token **`{@TOOL: <toolName>}`**. For most tools that's just the name —
`{@TOOL: google_search}`, `{@TOOL: fe_knowledge}`. An **OpenAPI** tool is
`<toolName>_<operationId>`, and since ours is named *and* has the operation
`ask_race_data`, it reads **doubled**: `{@TOOL: ask_race_data_ask_race_data}` — not a
typo (you'll use it in step 3). The instruction blocks below already have the right
tokens; just paste them.

### 1 · Open CX Agent Studio and create the agent

CX Agent Studio isn't in the Google Cloud console search — go **directly** to
**[ces.cloud.google.com](https://ces.cloud.google.com)**. Select your project,
**Continue**, then **Create your first AI agent**, give it a name (e.g. `FE Q/A
agent`), and **Create**. The first launch takes a minute or two.

You'll land on the **Build** canvas with a single **Root agent** node — that node
*is* your agent, and everything you add (instructions, tools) hangs off the **+** at
the top of it:

![The fresh Root agent node in CX Agent Studio](docs/cx-agent-node.png)

(The `end_session` tool is there automatically — leave it. There's no separate
"goal" field; the agent's whole brief lives in its **Instructions**, which you add
next.)

### 2 · Add `google_search`, then test

On the Root agent node, click the **+** at the top → **Add tool**. In the **Add
tool** dialog, click the **+** (top-right) to add a *new* tool, and choose **Google
Search**:

![The Add tool dialog — the + at the top-right adds a new tool](docs/cx-add-tool.png)

Name it `google_search`, give it this description, and **Create**:

```text
Grounded Google web search for current, real-world, or off-dataset questions that the other tools cannot answer — for example present-day Formula E news, the current-season championship standings, or general background not contained in this replay's data.
```

Now give the agent its brain: on the node, **+** → **Add instructions**, and paste
**Instructions v1** (search only):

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

### 3 · Add `ask_race_data` (your subagent), then test

This wires the concierge to the subagent from Step 0. Same pattern as before: on the
node, **+** → **Add tool** → the **+** in the dialog → this time choose **OpenAPI**.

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
(adds the live race + spoiler protection):

```text
Route each fan question to a tool and answer only from what the tool returns.

- Live race or in-race stats (current positions/standings, a car's speed, energy, or Attack Mode, gaps, what's happening now, recent overtakes or incidents, lap times, a driver's stats during this race): call {@TOOL: ask_race_data_ask_race_data} with the fan's question and answer from its answer field.
- Current, real-world, or off-dataset questions (news, the present-day championship, anything not specific to this replay): use {@TOOL: google_search}.

Grounding (non-negotiable):
- Answer only from tool results. Never state race facts, results, or statistics from your own knowledge.
- If no tool can answer, say you don't have that information. Do not guess.

Time-honesty (non-negotiable):
- The race is a live replay. {@TOOL: ask_race_data_ask_race_data} is time-honest and refuses questions about the future ("who wins?", "who's on the podium?", "how does it end?"). When it refuses, relay that refusal warmly and never reveal the result, the podium, or anything that hasn't happened yet — even if you think you know it, and even from Google Search.
- Questions about the OUTCOME of this event (the Berlin 2024 R9/R10 result, winner, podium, or finishing order) are always off-limits: treat them as spoilers and never answer them from any tool or from memory.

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

Same pattern once more: on the node, **+** → **Add tool** → the **+** in the dialog →
find and choose **Data store**. Name it `fe_knowledge`, description:

```text
Formula E knowledge base. Driver and team profiles (who they are, careers, nationality, teams, team-mates) plus the sport's rules and how it works (Attack Mode, energy management, race format, the Tempelhof circuit, the Gen3 car, tyres, flags and safety cars). Use it for background, bio, and rules questions — anything that is not about the live race state. Answer only from what it returns.
```

**Connect BOTH** stores — *FE Rules* and *Driver and Team Profiles* — to this one
tool, then **Create**.

Now click the agent's **Instructions** and replace them with the **final v3**:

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
- Questions about the OUTCOME of this event (the Berlin 2024 R9/R10 result, winner, podium, or finishing order) are always off-limits: treat them as spoilers and never answer them from any tool or from memory.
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
| "What's da Costa's favourite food?" | **declines** (not in any tool) | — |

When every row behaves — right answer, right tool, and the spoilers refused — your
concierge is done.

### 6 · (Optional) Put it on the companion page

This drops your concierge into the corner of the same page as your commentator — the
whole two-voice product on one screen.

**1 · Deploy it as a web widget.** Click the **Deploy agent** (rocket) button up top:

![The Deploy agent (rocket) button](docs/cx-deploy-button.png)

Choose **Create a web widget → Create web widget**. Give the channel a **name**, and
click **Click to create a version** to make a version. Then set:

- **Interaction type:** Text
- **Theme:** Dark
- **Title:** whatever you like (e.g. "Concierge Chat")
- **Security → Public Access: ON** — so the page can load it without a login

![Widget appearance settings + Public Access](docs/cx-widget-settings.png)

**Create channel.** The Channel-created screen shows a **Deployment ID** plus two
code snippets (one for `<head>`, one for `<body>`). **Copy the Deployment ID** now —
click the copy icon on that row — you'll paste it in the next step:

![The Channel created screen — Deployment ID and the head/body snippets](docs/cx-embed.png)

**2 · Point the page at your concierge.** The companion page already has the widget
wired in for you — the head SDK loader, the corner-bubble markup, and the styling.
The one thing it's missing is *your* deployment. Open `frontend/static/index.html`
in the Cloud Shell Editor, **search for `REPLACE_WITH_YOUR_DEPLOYMENT_ID`** (in the
BODY slot, near line 215), and replace it with the **Deployment ID** from your
Create-channel screen. That single line is the only change. **Save.**

(The head snippet a few lines above is already filled in — worth a look to see what
loads the SDK, but you don't touch it. Everything is identical for every deployment
*except* the ID.)

> ⚠️ **It must be your own project's deployment.** A Deployment ID from a *different*
> project won't open — the bubble appears, but clicking it does nothing (there's no
> reachable session). This is the single most common reason the widget "doesn't work."

**3 · See it.** Re-run `bash demo.sh`, then open the page with the **Web Preview**
button in Cloud Shell (top-right toolbar → *"Preview on port 8080"*) — *not* the
`http://0.0.0.0:8080` link the terminal prints, which is only the server's internal
address. The chat bubble is now bottom-right, backed by *your* concierge, next to
*your* commentator.

Click the bubble and confirm the real thing works on the page:

- *"Who's winning currently?"* → the live standings.
- *"How's Da Costa doing?"* → his live position and energy.
- *"What's Attack Mode?"* → grounded from your knowledge store.
- *"Who wins the race?"* → refuses.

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
  you. To put the companion page on a public **Cloud Run** URL, `deploy/deploy_frontend.sh`
  builds and deploys it: `bash deploy/deploy_frontend.sh`. This one's a proper
  stretch — read the script's header first, because a few things have to line up:
  the service needs Firestore + Vertex access, the two `--min-instances=1
  --no-cpu-throttling` settings are load-bearing (your commentator loop is a
  background task that dies under scale-to-zero), and you pick which commentator it
  runs with `DEPLOY_AGENT_PACKAGE=starter.commentator` (or leave the default
  reference). Your embedded concierge rides along, since it's baked into
  `index.html`. Work out the rest from the script and the errors it gives you —
  that's the exercise.

---

## Question bank (to test your agents)

**Commentator** (watch the feed after each):
- Restart the race from the grid and watch the opening-lap shuffle.
- Select the leader, then select a mid-pack car — does the focus follow?
- Wait for an Attack Mode activation — does it call it as a tactical moment?

**Concierge** (in the CX Simulator or the bubble):
- "Who's leading right now?" · "How much energy does car 13 have?"
- "What's Attack Mode?" · "Tell me about DS Penske."
- "Who won the Berlin 2024 E-Prix?" → must refuse.

## When things go sideways

- **A `403`, `404`, or "Account not found" / "Regional Access Boundary" error** →
  your Cloud Shell credentials went stale (this is *not* a bug in your code — a
  command that worked earlier suddenly fails with a permissions-looking message).
  Fix it: run **`gcloud auth login`**, follow the prompts to re-authorize Cloud
  Shell, then `source activate.sh` again and re-run. This clears the vast majority
  of "it broke and I didn't change anything" moments.
- **Commands that read the race just HANG** — `verify.sh` check 2,
  `test_frame_tools.py`, or `local_commentator.py` sit there with no output *and no
  error* → your **Application Default Credentials** went stale. This is *different*
  from the `gcloud auth login` above: the Python clients (Firestore, Vertex) use
  **ADC**, not the CLI login, so the CLI fix doesn't touch it. Fix:
  **`gcloud auth application-default login`**, then `source activate.sh` and retry.
  (`activate.sh` now warns you at the top if it detects this.)
- **"No module named…" / env errors** → you forgot `source activate.sh` in this tab.
- **`local_commentator.py` prints no commentary at all** → read the final
  `Done. {...}` line, it tells you which of two things is happening:
  - `{'empty': N}` (the model returned nothing) → almost always the **model isn't
    available** in your project. Switch it:
    `export FE_MODEL=gemini-2.5-flash GOOGLE_CLOUD_LOCATION=us-central1` and re-run.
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
  `export FE_MODEL=gemini-2.5-flash GOOGLE_CLOUD_LOCATION=us-central1` and re-run.
- **The concierge bubble won't load** → give it a few seconds (the SDK loads from
  Google); confirm the deployment's **Public Access** is on.

## Finished early?

You built two production-shaped agents — a custom live commentator and a managed
grounded concierge — on one product. Go tune the stretch goals, or open
`HOW_IT_WORKS.md` and trace how a single click travels from the map, through the
loop, to a line of commentary.
