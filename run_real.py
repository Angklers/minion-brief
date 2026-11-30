"""Real-model run of minion-brief (stage 2 entry point).

Usage (after the model is available — see docs/BLOCKERS.md):
    # Z.ai free key (recommended):
    export ZAI_API_KEY=...
    .venv/bin/python run_real.py --provider zai --model glm-4.7-flash
    # or local Ollama (no key):
    .venv/bin/python run_real.py --provider ollama --model qwen2.5:0.5b

The run uses a logging approval callback: every approval request is
printed and auto-approved, so the confirmation path is observed instead
of blocking on interactive input.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

os.environ.setdefault("OPENMINION_HOME", str(ROOT))
os.environ.setdefault("OPENMINION_DATA_ROOT", str(ROOT / ".openminion"))

from minion_brief.agent import build_agent  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Real-model minion-brief run.")
    parser.add_argument("--provider", default="ollama")
    parser.add_argument("--model", default="qwen2.5:0.5b")
    parser.add_argument("--notes", default="data/notes.md")
    parser.add_argument("--out", default="out/brief.md")
    parser.add_argument("--session", default="brief-real-1")
    parser.add_argument("--timeout", type=float, default=600)
    args = parser.parse_args(argv)

    approvals: list[dict] = []

    def approve(action: str, details: dict, context: str) -> bool:
        entry = {"action": action, "context": context, "details": details}
        approvals.append(entry)
        print(f"[approval] action={action} context={context} details={json.dumps(details)[:300]}")
        return True

    prompt = (
        f"Brief the research notes in {args.notes} and write the brief "
        f"to {args.out}."
    )
    print(f"[minion-brief] provider={args.provider} model={args.model}")
    print(f"[minion-brief] prompt: {prompt}")
    config_path = str(ROOT / ".openminion" / f"agents-{args.provider}.json")
    with build_agent(
        session_id=args.session,
        config_path=config_path,
        agent_id="minion-brief",
        model=args.model,
    ) as agent:
        result = agent.run(
            prompt, approval_callback=approve, timeout_seconds=args.timeout
        )
    print(f"[minion-brief] reply: {result.text}")
    print(f"[minion-brief] approvals requested: {len(approvals)}")
    out_path = ROOT / args.out
    print(f"[minion-brief] out exists: {out_path.exists()}")
    if out_path.exists():
        print("--- out/brief.md ---")
        print(out_path.read_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
