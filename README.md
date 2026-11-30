# minion-brief — a research-brief agent on the OpenMinion 0.1 Python SDK

A small, working agent for Cortensor Hackathon #5. It reads a file of raw,
dated research notes and produces a short structured brief (totals per day +
top highlights) as a Markdown file.

## Quick start

```bash
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

### Demo mode (no model key needed)

The echo provider proves the runtime plumbing (config, sessions, run state)
but does **not** call a model and does **not** exercise tool use:

```bash
export OPENMINION_HOME="$PWD" OPENMINION_DATA_ROOT="$PWD/.openminion"
.venv/bin/openminion config init --provider echo
.venv/bin/python -m minion_brief.run --notes data/notes.md --out out/brief.md
```

### Real model-backed run (verified 30 Nov 2026)

The agent runs end to end on a real model through OpenRouter's free tier
— no payment method, no credits bought. The model is
`nvidia/nemotron-3-ultra-550b-a55b:free` (1M context, tool calling verified
in an independent Nov 2026 benchmark: 20/20 requests answered, 7/7 tool
calls). The key is supplied through the environment, never stored in the
repo; `run_with_openrouter.py` fetches it from the local credential store
as a surrogate at run time:

```bash
export OPENMINION_HOME="$PWD" OPENMINION_DATA_ROOT="$PWD/.openminion"
python3 run_with_openrouter.py setup --provider openrouter \
  --model nvidia/nemotron-3-ultra-550b-a55b:free --no-chat --agent minion-brief
python3 run_with_openrouter.py run-real brief-or-1
```

Verified output (session `brief-or-1`, 30 Nov 2026 ~10.28 WIB): the agent
called `read_notes`, `count_entries` and `write_brief`, one approval was
requested for the write and auto-approved, and `out/brief.md` was written —
9 entries across 2026-11-24 → 2026-11-29 plus the 3 highlights. Free-tier
limits: 20 requests/minute, 50/day (1,000/day after $10 of credits bought
once). The same run was attempted on Z.ai `glm-4.7-flash` first and failed
three times: the SDK's task-context guard rejected a text-only reply, and
the free tier rate-limited (429) the tool-calling requests — see
`docs/BLOCKERS.md`. The Z.ai path is kept as a fallback
(`run_with_zai.py`, `.openminion/agents-zai.json`).

## How it works

`src/minion_brief/agent.py` defines three structured tools:

| Tool | Scope | What it does |
|---|---|---|
| `read_notes` | READ_ONLY, idempotent | Reads the notes file |
| `count_entries` | READ_ONLY, idempotent | Counts dated entries per day (deterministic) |
| `write_brief` | write | Writes the brief Markdown file |

`Agent` runs one turn with a fixed `session_id` (`brief-demo-1`), so runs are
durable and repeatable: a second run in the same session can refer back to
the first brief. The write tool is intentionally left under the default
action policy (`require_confirm`) so the confirmation path is exercised;
see `docs/BUILDING_BLOCKS.md` for what happened.

## Tests

```bash
.venv/bin/python -m pytest tests/ -q        # tool unit tests (no model)
.venv/bin/python test_smoke.py              # one echo turn, proves plumbing
```

## Hackathon submission status

Stage 1 done: research + working prototype on the echo provider.
Stage 2 done: a real model-backed run (OpenRouter free, session
`brief-or-1`, verified 30 Nov 2026) and the 1–5 minute demo video
(`out/demo.mp4`, rendered with Remotion from the real run output).
Still open: DoraHacks registration and the submission PR to the dedicated
Hackathon #5 repository (URL not published yet — see `docs/BLOCKERS.md`).

## Demo video

`out/demo.mp4` (100 s, 1280x720, h264) plays back the real `brief-or-1`
terminal output, the brief the agent wrote, and what works vs what is
broken. Rendered with Remotion from `~/workspace/remotion-test`, composition
`MinionBriefDemo`:

```bash
cd ~/workspace/remotion-test
npx remotion render MinionBriefDemo ~/workspace/cortensor-hackathon/out/demo.mp4 --codec=h264 --crf=20 --muted
```

## Links

- Hackathon: https://dorahacks.io/hackathon/2418/detail
- OpenMinion repo: https://github.com/OpenMinion/openminion
- OpenMinion docs: https://www.openminion.com
