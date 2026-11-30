"""Run one minion-brief turn.

Usage:
    python -m minion_brief.run [--notes data/notes.md] [--out out/brief.md]
                               [--prompt "..."] [--session brief-demo-1]

The provider comes from the project config (.openminion/agents.json):
echo for the credential-free demo, or any real provider (openai, groq,
deepseek, ollama, cortensor-portal, ...) once configured.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from minion_brief.agent import build_agent  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run one minion-brief turn.")
    parser.add_argument("--notes", default="data/notes.md")
    parser.add_argument("--out", default="out/brief.md")
    parser.add_argument(
        "--prompt",
        default="",
        help="Prompt for the agent (default: brief the notes file).",
    )
    parser.add_argument("--session", default="brief-demo-1")
    args = parser.parse_args(argv)

    prompt = args.prompt or (
        f"Brief the research notes in {args.notes} and write the brief "
        f"to {args.out}."
    )
    print(f"[minion-brief] prompt: {prompt}")
    print(f"[minion-brief] session: {args.session}")
    with build_agent(session_id=args.session) as agent:
        result = agent.run(prompt)
    print(f"[minion-brief] reply: {result.text}")
    print(f"[minion-brief] session_id: {result.session_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
