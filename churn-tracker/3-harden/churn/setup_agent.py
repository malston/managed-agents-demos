"""One-time setup: upload the business team's Skill, then create the environment and agent.

    python -m churn.setup_agent            # first time
    python -m churn.setup_agent --update   # push Skill or prompt changes as a new agent version

The Skill comes straight from ../2-package/churn-brief, so the business owner's
edits reach the agent on the next --update. Agent versions are pinned per run
(see run_weekly), so an update reaches production only when you change the
pinned version in .agent.json. That is the launch gate.

On self-hosted Managed Agents (Path C) the Skills API isn't confirmed, so the
SKILL.md text is added to the system prompt instead.
"""

from __future__ import annotations

import argparse
import json
from typing import Any

from churn import AGENT_MODEL, SKILL_DIR, STATE_FILE, SYSTEM_PROMPT
from churn.cma import client, is_self_hosted

# Least privilege: the agent's own tools only, web off. "auto" lets the server
# allow low-risk calls and pause on unclear ones; run_weekly denies any pause.
TOOLS: list[dict[str, Any]] = [
    {
        "type": "agent_toolset_20260401",
        "default_config": {"enabled": True, "permission_policy": {"type": "auto"}},
        "configs": [
            {"name": "web_fetch", "enabled": False},
            {"name": "web_search", "enabled": False},
        ],
    }
]


def system_prompt() -> str:
    prompt = SYSTEM_PROMPT.read_text()
    if is_self_hosted():
        prompt += "\n\n# churn-brief skill\n\n" + (SKILL_DIR / "SKILL.md").read_text()
        prompt += "\n\n# Example of a good brief\n\n" + (SKILL_DIR / "examples" / "brief-A001.md").read_text()
    return prompt


def upload_skill(c: Any) -> list[dict[str, Any]]:
    if is_self_hosted():
        return []
    from anthropic.lib import files_from_dir

    skill = c.skills.create(files=files_from_dir(str(SKILL_DIR)))
    print(f"Uploaded skill {skill.id} (version {skill.latest_version_id})")
    return [{"type": "custom", "skill_id": skill.id, "version": "latest"}]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--update", action="store_true", help="push Skill or prompt changes as a new version")
    parser.add_argument("--environment", default="churn-briefs", help="self-hosted only: environment name on your server")
    args = parser.parse_args()
    c = client()

    if STATE_FILE.exists() and not args.update:
        state = json.loads(STATE_FILE.read_text())
        print(f"Already set up: agent {state['agent_id']} v{state['agent_version']}. Use --update.")
        return

    skills = upload_skill(c)

    if args.update:
        state = json.loads(STATE_FILE.read_text())
        agent = c.beta.agents.update(
            state["agent_id"],
            version=state["agent_version"],
            system=system_prompt(),
            tools=TOOLS,  # type: ignore[arg-type]
            skills=skills,  # type: ignore[arg-type]
        )
        print(f"Agent {agent.id} is now at version {agent.version}.")
        print(f"Runs stay on v{state['agent_version']} until you promote: set agent_version in {STATE_FILE.name}.")
        state["latest_version"] = agent.version
        STATE_FILE.write_text(json.dumps(state, indent=2) + "\n")
        return

    if is_self_hosted():
        # Environments on your own cma-server come from its configuration (Helm values).
        environment = next((e for e in c.beta.environments.list() if e.name == args.environment), None)
        if environment is None:
            raise SystemExit(f"No environment named {args.environment!r} on your cma-server.")
    else:
        environment = c.beta.environments.create(
            name="churn-briefs",
            # No open internet. The job reads mounted files only.
            config={"type": "cloud", "networking": {"type": "limited", "allow_package_managers": False}},
        )
    agent = c.beta.agents.create(
        name="Churn Brief Writer",
        model=AGENT_MODEL,
        system=system_prompt(),
        tools=TOOLS,  # type: ignore[arg-type]
        skills=skills,  # type: ignore[arg-type]
    )
    state = {
        "environment_id": environment.id,
        "agent_id": agent.id,
        "agent_version": agent.version,  # the version production runs; bump it to promote
        "latest_version": agent.version,
    }
    STATE_FILE.write_text(json.dumps(state, indent=2) + "\n")
    print(f"Created environment {environment.id} and agent {agent.id} v{agent.version}. Saved {STATE_FILE}")


if __name__ == "__main__":
    main()
