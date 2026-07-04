"""Agent invocation seam — one interface over the in-process agent.

The commentator loop and the concierge's Q&A handler call fire()/ask() through
LocalAgentClient, which runs the ADK agent in-process (InMemoryRunner). Editing
prompts.py and restarting uvicorn is a seconds-long loop.

    AGENT_PACKAGE   WHICH agent package the frontend loads — the starter/solution
                    seam:
                      solution.commentator   the complete reference
                      starter.commentator    the student build
                    Both packages share the same internal shape (agent, prompts,
                    config, snapshot, tools.state_client), so the frontend resolves
                    them through agent_module() below and a student's persona drives
                    the loop exactly as the reference does. The default here (the
                    reference) is what a container without activate.sh gets;
                    activate.sh exports the per-session choice for local work.
"""
from __future__ import annotations

import asyncio
import logging
import os
import threading
import time
import uuid

logger = logging.getLogger("agent_client")

APP_NAME = "commentator_frontend"
USER_ID = "commentator"

# Hard LLM-call ceilings.
MAX_LLM_CALLS_PER_TRIGGER = 4
MAX_LLM_CALLS_PER_QA = int(os.environ.get("QA_MAX_LLM_CALLS", "30"))
# The Q&A ceiling is a circuit breaker, not policy — only true runaways reach it,
# and a stuck ask must not burn the shared quota pool forever. Raise it with
# QA_MAX_LLM_CALLS if a legitimate fused chain ever needs more. Proactive lines
# keep their hard 4 (a late line is worse than a dropped one).
QA_SESSION_ID = "commentator-qa"  # persistent — Q&A keeps conversational context


# ============================================================================
# The package seam (lives in shared/agent_pkg.py so the dev scripts resolve the
# same package). Re-exported here because the commentator loop and main import
# it from this module.
# ============================================================================

from shared.agent_pkg import AGENT_PACKAGE, agent_module  # noqa: F401  (re-export)


# ============================================================================
# Local: the ADK agent runs in-process (InMemoryRunner).
# ============================================================================


class LocalAgentClient:
    """Runs the ADK agent inside the frontend process."""

    def __init__(self) -> None:
        # Deferred imports: only local mode pays the ADK/Toolbox import cost
        # (and the TOOLBOX_URL requirement that comes with the agent module).
        from google.adk.runners import InMemoryRunner

        root_agent = agent_module("agent").root_agent
        if root_agent is None:
            raise RuntimeError(
                f"root_agent is None in package '{AGENT_PACKAGE}'. Build your "
                "commentator in starter/commentator/agent.py (Challenge 1) first — "
                "or run the finished reference with:  RUN_SOLUTION=1 bash demo.sh"
            )

        self.runner = InMemoryRunner(agent=root_agent, app_name=APP_NAME)
        self._qa_session_id: str | None = None

    async def _run(self, session_id: str, message: str, max_llm_calls: int
                   ) -> tuple[str, int]:
        from google.adk.agents.run_config import RunConfig
        from google.genai import types

        msg = types.Content(role="user", parts=[types.Part(text=message)])
        tool_calls = 0
        final: list[str] = []
        async for event in self.runner.run_async(
            user_id=USER_ID, session_id=session_id, new_message=msg,
            run_config=RunConfig(max_llm_calls=max_llm_calls),
        ):
            tool_calls += len(event.get_function_calls())
            if event.is_final_response() and event.content and event.content.parts:
                for part in event.content.parts:
                    if getattr(part, "text", None):
                        final.append(part.text)
        return "".join(final).strip(), tool_calls

    async def fire(self, prompt: str) -> tuple[str, int, float]:
        """One proactive call in a FRESH session. Returns (text, tools, secs).
        May raise (incl. LlmCallsLimitExceededError) — caller drops the call."""
        session_id = f"trigger-{uuid.uuid4().hex[:8]}"
        await self.runner.session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=session_id
        )
        t0 = time.monotonic()
        text, tools = await self._run(session_id, prompt,
                                      MAX_LLM_CALLS_PER_TRIGGER)
        return text, tools, time.monotonic() - t0

    async def ask(self, question: str) -> str:
        """Q&A in a PERSISTENT session — follow-ups keep context. The session
        rotates on replay restart (reset_qa_session), so a new race never
        inherits tool results from the previous one.
        """
        if self._qa_session_id is None:
            self._qa_session_id = f"{QA_SESSION_ID}-{uuid.uuid4().hex[:8]}"
            await self.runner.session_service.create_session(
                app_name=APP_NAME, user_id=USER_ID,
                session_id=self._qa_session_id,
            )
        text, _ = await self._run(self._qa_session_id, question,
                                  MAX_LLM_CALLS_PER_QA)
        return text

    def reset_qa_session(self) -> None:
        """Drop the persistent Q&A session; the next ask starts fresh."""
        self._qa_session_id = None

    async def close(self) -> None:
        await self.runner.close()


# ============================================================================
# Factory
# ============================================================================


def make_agent_client():
    """Build the agent client — the commentator runs in-process (InMemoryRunner)."""
    logger.info("agent client: package %s (InMemoryRunner in-process)", AGENT_PACKAGE)
    return LocalAgentClient()
