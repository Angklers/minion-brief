#!/usr/bin/env python3
"""Run an OpenMinion command with the Z.ai key from the custom.zai connector.

The key is fetched as a surrogate from authd and placed in ZAI_API_KEY for
the child process only. Sentinel swaps the surrogate for the real key on
approved egress to api.z.ai. The surrogate is never printed or stored.

Also unsets NO_PROXY/no_proxy in the child env: OpenMinion builds
httpx.Client(trust_env=True), which crashes on IPv6 literals in NO_PROXY
(see repro_ollama.py / docs/BLOCKERS.md).

Usage:
    python3 run_with_zai.py <openminion args...>
    python3 run_with_zai.py setup --provider zai --model glm-4.7-flash --no-chat --agent minion-brief
    python3 run_with_zai.py run-real   # runs run_real.py --provider zai --model glm-4.7-flash
"""
import os
import subprocess
import sys

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import dynamic_credential_entry

ROOT = "/home/hatch/workspace/cortensor-hackathon"
VENV_BIN = os.path.join(ROOT, ".venv", "bin")


def main(argv):
    if not argv:
        print("usage: run_with_zai.py <openminion args...> | run-real", file=sys.stderr)
        return 2
    entry = dynamic_credential_entry("custom.zai")
    key = str(entry["surrogate"]).strip()
    if not key.startswith("hsurr:"):
        print("authd did not return a surrogate", file=sys.stderr)
        return 1
    env = dict(os.environ)
    env["ZAI_API_KEY"] = key
    env["OPENMINION_HOME"] = ROOT
    env["OPENMINION_DATA_ROOT"] = os.path.join(ROOT, ".openminion")
    for var in ("NO_PROXY", "no_proxy"):
        env.pop(var, None)
    if argv[0] == "run-real":
        session = argv[1] if len(argv) > 1 else "brief-real-1"
        cmd = [os.path.join(VENV_BIN, "python"), os.path.join(ROOT, "run_real.py"),
               "--provider", "zai", "--model", "glm-4.7-flash",
               "--session", session]
    else:
        cmd = [os.path.join(VENV_BIN, "openminion")] + argv
    result = subprocess.run(cmd, env=env)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
