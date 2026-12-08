"""Commentator agent (ADK) — pure wiring.

  - NO ToolboxToolset: the commentator narrates the live field, it does not
    query BigQuery history. (Stats questions belong to the CX concierge and
    its race-data subagent.)
  - Tools are the FIELD-WIDE frame tools (see tools/frame_tools.py), which take
    an optional `selected_car` so commentary can narrow focus.

`adk web` discovers this module via solution/commentator/__init__.py.

Required env (exported by `source activate.sh`):
  GOOGLE_GENAI_USE_VERTEXAI=1
  GOOGLE_CLOUD_PROJECT=<lab project>
  GOOGLE_CLOUD_LOCATION=global
"""
from __future__ import annotations

import os

from google.adk.agents import Agent
from google.genai import types

from solution.commentator.prompts import (
    ROOT_AGENT_DESCRIPTION,
    ROOT_AGENT_INSTRUCTION,
)
from solution.commentator.tools.frame_tools import (
    get_field_state,
    get_recent_events,
    get_events_in_range,
    get_field_am_status,
)

MODEL = os.environ.get("FE_MODEL", "gemini-4-hydrogen")

# gemini-4-hydrogen thinks at HIGH unless told otherwise. That is right for hard
# reasoning and too slow for live play-by-play, so we pin the level. FE_THINKING_LEVEL
# takes low | medium | high | xhigh; "default" hands the choice back to the model.
_THINKING_LEVEL = os.environ.get("FE_THINKING_LEVEL", "low").strip().upper()
THINKING_CONFIG = (
    types.ThinkingConfig(thinking_level=_THINKING_LEVEL)
    if _THINKING_LEVEL not in ("", "DEFAULT") else None
)

# Retry/backoff config (the loop owns higher-level retry semantics; fail fast
# per LLM step).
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

root_agent = Agent(
    name="commentator",
    model=MODEL,
    generate_content_config=shared_config,
    description=ROOT_AGENT_DESCRIPTION,
    instruction=ROOT_AGENT_INSTRUCTION,
    tools=[
        get_field_state,
        get_recent_events,
        get_events_in_range,
        get_field_am_status,
    ],
)
