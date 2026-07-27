# CX Concierge — STARTER

There is nothing to edit in this folder. Your concierge is built **entirely in the
browser**, in CX Agent Studio — no files, no code, nothing to deploy.

> **Follow `STUDENT_GUIDE.md` → Challenge 5.** It has the full click-by-click
> walkthrough: create the agent, add the three tools one at a time, grow the
> instructions after each, then test the routing. That's the build.
>
> (`solution/cx_concierge/BUILD_CONCIERGE.md` is the *operator's* reference for the
> person running the event. You don't need it — everything you need is inline in
> Challenge 5.)

## What you'll wire, in this order

Each tool gets added, tested, and then the instructions grow to match — so you
watch the agent gain one capability at a time.

1. **Google Search** (`google_search`) — current, real-world, off-replay questions.
2. **OpenAPI tool → the race-data subagent** (`ask_race_data`) — the live race and
   in-race stats. Paste the schema from
   `solution/race_data_subagent/openapi_ask_race_data.yaml`, swap in your
   `$SUBAGENT_URL`, and choose **Service agent ID token** auth. The subagent itself
   is already deployed for you by `setup/all.sh`; you never build or edit it.
3. **Data store tool** (`fe_knowledge`) — over **both** knowledge stores you created
   in Step 0 (*FE Rules* and *Driver and Team Profiles*), for bios and rules.

Then the **instructions** that route each question type to the right tool, answer
only from tool results, and stay time-honest — never spoiling the replay's result,
not even by way of Google Search.

## What's in this folder

`grounding/` and `app_config/` are placeholders that document where the concierge's
authored source material lives. The real grounding corpus — the driver/team profiles
and the FE rules — is in `solution/cx_concierge/grounding/`, and it's already staged
in the shared Cloud Storage bucket your data stores point at. You don't touch either
during the event.
