"""Managed Agents clients and the event loop the weekly run uses.

The sessions API is the same on every path, so only the client changes:

- Path A, Claude Platform on AWS: CMA_PLATFORM=aws (IAM, PrivateLink, AWS Marketplace bill)
- Path B, Claude API: the default (ANTHROPIC_API_KEY or `ant auth login`)
- Path C, self-hosted Managed Agents with Bedrock: CMA_SELF_HOSTED_URL and
  CMA_SELF_HOSTED_API_KEY point at your own cma-server
"""

from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import anthropic

BETA = "managed-agents-2026-04-01"


def client() -> anthropic.Anthropic:
    base_url = os.environ.get("CMA_SELF_HOSTED_URL")
    if base_url:
        api_key = os.environ.get("CMA_SELF_HOSTED_API_KEY")
        if not api_key:
            sys.exit("Set CMA_SELF_HOSTED_API_KEY along with CMA_SELF_HOSTED_URL.")
        return anthropic.Anthropic(base_url=base_url, api_key=api_key)
    if os.environ.get("CMA_PLATFORM") == "aws":
        from anthropic import AnthropicAWS  # needs anthropic[aws], AWS_REGION, ANTHROPIC_AWS_WORKSPACE_ID

        return AnthropicAWS()
    return anthropic.Anthropic()


def is_self_hosted() -> bool:
    return bool(os.environ.get("CMA_SELF_HOSTED_URL"))


@dataclass
class RunResult:
    stop_reason: str = "stream_closed"
    tool_calls: int = 0
    outcome_results: list[str] = field(default_factory=list)
    denied_approvals: int = 0
    summary: list[str] = field(default_factory=list)


def run_until_idle(c: anthropic.Anthropic, session_id: str, kickoff: dict[str, Any]) -> RunResult:
    """Send the kickoff event and follow the session until the agent stops.

    This runs unattended, so any tool call the server pauses on is denied
    rather than left waiting for a person. A paused call with nobody to answer
    it would hold the session forever.
    """
    result = RunResult()
    with c.beta.sessions.events.stream(session_id) as stream:  # open first, so no event is missed
        c.beta.sessions.events.send(session_id, events=[kickoff])  # type: ignore[list-item]
        for event in stream:
            if event.type == "agent.message":
                text = "".join(b.text for b in event.content if b.type == "text")
                if text:
                    result.summary.append(text)
            elif event.type == "agent.tool_use":
                result.tool_calls += 1
                if event.evaluated_permission == "ask":
                    result.denied_approvals += 1
                    print(f"[deny] {event.name} {json.dumps(event.input)[:200]}", flush=True)
                    c.beta.sessions.events.send(
                        session_id,
                        events=[{"type": "user.tool_confirmation", "tool_use_id": event.id, "result": "deny"}],
                    )
            elif event.type == "span.outcome_evaluation_end":
                result.outcome_results.append(event.result)
                print(f"[grader] iteration {event.iteration}: {event.result}\n{event.explanation}", flush=True)
            elif event.type == "session.error":
                print(f"[error] {event.error}", file=sys.stderr, flush=True)
            elif event.type == "session.status_idle":
                if event.stop_reason.type != "requires_action":
                    result.stop_reason = event.stop_reason.type
                    return result
            elif event.type == "session.status_terminated":
                result.stop_reason = "terminated"
                return result
    return result


def download_outputs(c: anthropic.Anthropic, session_id: str, out_dir: Path) -> list[Path]:
    """Download what the agent wrote to /mnt/session/outputs/ (hosted paths only).

    Outputs can appear a few seconds after the session goes idle, so retry briefly.
    The Files API isn't in self-hosted Managed Agents; there, read the briefs
    from the agent's final message or from your own storage instead.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    for _ in range(5):
        files = c.beta.files.list(scope_id=session_id, betas=[BETA])
        if files.data:
            saved = []
            for f in files.data:
                dest = out_dir / Path(f.filename).name
                c.files.download(f.id).write_to_file(dest)
                saved.append(dest)
            return saved
        time.sleep(2)
    return []
