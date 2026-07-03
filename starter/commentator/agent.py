"""Commentator agent (ADK) — STARTER. Stand up the broadcaster here.

This file is short on purpose. Almost everything is given; you wire the agent
together in ONE place (the `root_agent` TODO below).

What's already given:
  - MODEL — the Gemini model the agent runs on (the FE_MODEL knob);
  - shared_config — retry/backoff so a momentary model hiccup doesn't drop a line;
  - your persona text, imported from prompts.py (that's YOUR build);
  - the four field-wide live tools, imported from tools/frame_tools.py (GIVEN
    infrastructure — they read the live race from Firestore).

Your job (Challenge 1): construct `root_agent`. You'll build it FIRST with
`tools=[]` and watch it invent the race, THEN add the four tools and watch it
narrate the real one. At runtime the agent takes each beat's prompt (the snapshot,
the ranked action, the "watching car N" line) and returns the next lines of
commentary.

`adk web` and the loop discover this module via __init__.py, which expects a
module-level `root_agent`.

Required env (exported by `source activate.sh`):
  GOOGLE_GENAI_USE_VERTEXAI=1
  GOOGLE_CLOUD_PROJECT=<lab project>
  GOOGLE_CLOUD_LOCATION=global
"""
from __future__ import annotations

import os

from google.adk.agents import Agent
from google.genai import types

# YOUR build — the persona you author in prompts.py:
from starter.commentator.prompts import (
    ROOT_AGENT_DESCRIPTION,
    ROOT_AGENT_INSTRUCTION,
)

# GIVEN infrastructure — the field-wide live tools (Firestore "now"). You don't
# need to read these; just register them on the agent so it can see the race.
from starter.commentator.tools.frame_tools import (
    get_field_state,
    get_recent_events,
    get_events_in_range,
    get_field_am_status,
)

# GIVEN — model knob and retry/backoff. Leave as-is.
MODEL = os.environ.get("FE_MODEL", "gemini-3.5-flash")

shared_config = types.GenerateContentConfig(
    http_options=types.HttpOptions(
        api_version="v1",
        headers={"X-Vertex-AI-LLM-Request-Type": "shared"},
        retry_options=types.HttpRetryOptions(
            attempts=4,
            initial_delay=0.5,
            max_delay=4.0,
            exp_base=2.0,
            jitter=1.0,
            http_status_codes=[408, 429, 500, 502, 503, 504],
        ),
    ),
)

# ----------------------------------------------------------------------------
# TODO(student): build the agent (Challenge 1).
#
# Replace `root_agent = None` with an ADK Agent. Pass:
#   name="commentator",
#   model=MODEL,
#   generate_content_config=shared_config,
#   description=ROOT_AGENT_DESCRIPTION,
#   instruction=ROOT_AGENT_INSTRUCTION,
#   tools=[...],
#
# Move 1: start with tools=[] and run it — with no way to see the race, it will
#         INVENT positions and moves (grounding matters!).
# Move 2: add the four tools and run it again — now it narrates the real race:
#   tools=[get_field_state, get_recent_events, get_events_in_range, get_field_am_status]
# ----------------------------------------------------------------------------

root_agent = None  # TODO(student): root_agent = Agent(...)
