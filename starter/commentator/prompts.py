"""Commentator prompts — STARTER. This is where you shape the commentator's VOICE.

An ADK agent has two pieces of text you set here:

  • DESCRIPTION — one sentence saying what this agent IS. Think of it as the
    agent's job title. (It matters most when agents are composed together and one
    has to pick which other agent to hand a task to.)

  • INSTRUCTION — the agent's "employee manual": who it is, how it talks, and the
    rules it must follow. This is where almost all of your work happens.

Both start deliberately basic below — just enough to get commentary on screen. You
grow the INSTRUCTION across the challenges into a real broadcaster's persona.

Keeping this text in its own file (instead of inline in agent.py) is deliberate:
an "employee manual" gets long, and in the real world it's often written by
non-engineers — technical writers, editors — who shouldn't have to touch agent
code. A separate prompts file lets them work in plain text/markdown.

The reference version is in solution/commentator/prompts.py if you get stuck — but
try your own first; that's the whole point.
"""
from __future__ import annotations

# ----------------------------------------------------------------------------
# DESCRIPTION — one sentence: what is this agent? (its "job title")
# ----------------------------------------------------------------------------
ROOT_AGENT_DESCRIPTION = "This is the race commentator providing a race blow-by-blow."  # TODO(student): one sentence.

# ----------------------------------------------------------------------------
# INSTRUCTION — the "employee manual": the persona + rules the model follows.
# This basic version just gets it talking; you'll grow it challenge by challenge.
# ----------------------------------------------------------------------------
ROOT_AGENT_INSTRUCTION = """
You are a live Formula E TV commentator. Describe what's happening in the race in an exciting way.
""".strip()


# ============================================================================
# GIVEN — you don't edit this. Every beat, the caller — frontend/commentator_loop.py
# in the real app, scripts/local_commentator.py when you test — calls
# build_commentary_prompt() to assemble the actual message it sends the model. Your
# ROOT_AGENT_INSTRUCTION above is the persona (WHO the agent is, permanently); this
# function builds the per-beat BRIEFING (what's happening RIGHT NOW) that the persona
# reacts to. It stitches four things together:
#   1. the lines the commentator just said (so it CONTINUES, and doesn't repeat);
#   2. the ranked ACTION since the last beat (from the deterministic scorer — the
#      "director" that decides what's worth talking about);
#   3. the live FIELD snapshot (the authoritative "now" it must narrate from); and
#   4. the fan's current selection ("watching car N"), when one is set.
# Reading this function tells you exactly what your agent receives each turn.
# ============================================================================


def build_commentary_prompt(
    recent_lines: str,
    action_json: str,
    snapshot_json: str,
    watching: str = "",
) -> str:
    watching_block = f"\n{watching}\n" if watching else ""
    recent_block = recent_lines.strip() or "(this is your opening line — set the scene.)"
    return f"""LIVE COMMENTARY — continue the call.
{watching_block}
You have just said (oldest first; CONTINUE from here, do NOT repeat these lines):
{recent_block}

Most significant action since your last line (ranked; empty list = a quiet spell):
{action_json}

Current field right now (authoritative — narrate only from this):
{snapshot_json}

Give your next 2-3 sentences of flowing commentary now. Lead with the front of
the race — or the selected car if one is set above — call any new action, and
build on your last line without repeating it. No tool calls."""
