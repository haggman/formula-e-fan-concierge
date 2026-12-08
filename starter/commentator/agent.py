"""Commentator agent (ADK) — STARTER. Stand up the broadcaster here.

This file is short on purpose. Almost everything is given; you wire the agent
together in ONE place (the `root_agent` TODO below).

What's already given:
  - MODEL — the Gemini model the agent runs on (the FE_MODEL knob);
  - shared_config — retry/backoff so a momentary model hiccup doesn't drop a line;
  - your persona text, imported from prompts.py (that's YOUR build);
  - the four field-wide live tools, imported from tools/frame_tools.py (GIVEN
    infrastructure — they read the live race from Firestore).

Your job (Challenge 1): construct `root_agent` from the pieces above — your persona
plus the four tools. At runtime a loop hands the agent each beat's prompt (the live
snapshot, the ranked action, the "watching car N" line) and it returns the next
lines of commentary. (The loop pushes it the snapshot, so it narrates from that and
rarely needs to call the tools — but a well-equipped agent keeps them on hand.)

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
MODEL = os.environ.get("FE_MODEL", "gemini-4-hydrogen")

# gemini-4-hydrogen thinks at HIGH unless told otherwise. That is right for hard
# reasoning and too slow for live play-by-play, so we pin the level. FE_THINKING_LEVEL
# takes low | medium | high | xhigh; "default" hands the choice back to the model.
_THINKING_LEVEL = os.environ.get("FE_THINKING_LEVEL", "low").strip().upper()
THINKING_CONFIG = (
    types.ThinkingConfig(thinking_level=_THINKING_LEVEL)
    if _THINKING_LEVEL not in ("", "DEFAULT") else None
)

shared_config = types.GenerateContentConfig(
    thinking_config=THINKING_CONFIG,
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
# Replace `root_agent = None` with an ADK `Agent` you assemble yourself. It needs a
# name, the MODEL, shared_config (as generate_content_config), the description and
# instruction imported from prompts.py, and the four tools imported above. Check
# the Agent class for the exact argument names.
# ----------------------------------------------------------------------------

root_agent = None  # TODO(student): root_agent = Agent(...)
