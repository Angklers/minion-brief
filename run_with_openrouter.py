#!/usr/bin/env python3
"""Run an OpenMinion command with the OpenRouter key from custom.openrouter.

Same pattern as run_with_zai.py: the key is fetched as a surrogate from authd
and placed in OPENROUTER_API_KEY for the child process only. Sentinel swaps
the surrogate for the real key on approved egress to openrouter.ai. The
surrogate is never printed or stored.

Also unsets NO_PROXY/no_proxy in the child env: OpenMinion builds
httpx.Client(trust_env=True), which crashes on IPv6 literals in NO_PROXY
(see repro_ollama.py / docs/BLOCKERS.md).

Usage:
    python3 run_with_openrouter.py <openminion args...>
    python3 run_with_openrouter.py setup --provider openrouter --model nvidia/nemotron-3-ultra-550b-a55b:free --no-chat --agent minion-brief
    python3 run_with_openrouter.py run-real [session]  # run_real.py --provider openrouter
"""
import os
import subprocess
import sys

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import dynamic_credential_entry

ROOT = "/home/hatch/workspace/cortensor-hackathon"
VENV_BIN = os.path.join(ROOT, ".venv", "bin")
MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"


def main(argv):
    if not argv:
        print("usage: run_with_openrouter.py <openminion args...> | run-real [session]", file=sys.stderr)
        return 2
    entry = dynamic_credential_entry("custom.openrouter")
    key = str(entry["surrogate"]).strip()
    if not key.startswith("hsurr:"):
        print("authd did not return a surrogate", file=sys.stderr)
        return 1
    env = dict(os.environ)
    env["OPENROUTER_API_KEY"] = key
    env["OPENMINION_HOME"] = ROOT
    env["OPENMINION_DATA_ROOT"] = os.path.join(ROOT, ".openminion")
    for var in ("NO_PROXY", "no_proxy"):
        env.pop(var, None)
    if argv[0] == "run-real":
        session = argv[1] if len(argv) > 1 else "brief-or-1"
        cmd = [os.path.join(VENV_BIN, "python"), os.path.join(ROOT, "run_real.py"),
               "--provider", "openrouter", "--model", MODEL,
               "--session", session]
    else:
        cmd = [os.path.join(VENV_BIN, "openminion")] + argv
    result = subprocess.run(cmd, env=env)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
