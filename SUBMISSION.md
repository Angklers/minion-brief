# Submission — minion-brief (Cortensor Hackathon #5)

> Draft PR body. Paste this into a pull request to the dedicated Hackathon
> #5 repository once its URL is published (it still says "will be added
> before kickoff" on the DoraHacks page as of 30 Nov 2026 — ask in the
> Cortensor Discord).

## minion-brief — a research-brief agent on the OpenMinion 0.1 Python SDK

**Source:** https://github.com/Angklers/minion-brief
**Demo video (1m40s):** https://github.com/Angklers/minion-brief/blob/main/out/demo.mp4
**Builder:** Angklers — https://dorahacks.io/builder/u_e1b168b62fc4be
(registered for Cortensor Hackathon #5 on 30 Nov 2026)

## What it does

A small agent that reads a file of raw, dated research notes and produces
a short structured brief (totals per day + top highlights) as a Markdown
file. One useful, repeatable workflow, no frontend, no multi-agent
complexity.

## OpenMinion SDK workflow

`src/minion_brief/agent.py` defines three structured tools:

| Tool | Scope | What it does |
|---|---|---|
| `read_notes` | READ_ONLY, idempotent | Reads the notes file |
| `count_entries` | READ_ONLY, idempotent | Counts dated entries per day (deterministic) |
| `write_brief` | write | Writes the brief Markdown file |

`Agent(tools=[...], session_id=...)` + `agent.run(prompt)` runs one turn
in a fixed session, so runs are durable and repeatable. The write tool
stays under the default action policy (`require_confirm`), so the
confirmation path is exercised: in the verified run, one `write_brief`
approval was requested and auto-approved by a logging callback, while
read-only tools were not prompted.

## Working example — verified real-model run

Session `brief-or-1`, 30 Nov 2026 ~10.28 WIB, model
`nvidia/nemotron-3-ultra-550b-a55b:free` via OpenRouter (free tier, $0):
the model called all three tools and wrote `out/brief.md` — 9 entries
across 2026-11-24 → 2026-11-29 plus 3 highlights. Full terminal output
is played back in the demo video; the brief itself is in the repo at
`out/brief.md`.

Reproduce it (needs any OpenAI-compatible key; OpenRouter `:free` works
with no payment method):

```bash
python3.12 -m venv .venv
.venv/bin/pip install -e .
export OPENMINION_HOME="$PWD" OPENMINION_DATA_ROOT="$PWD/.openminion"
python3 run_with_openrouter.py setup --provider openrouter \
  --model nvidia/nemotron-3-ultra-550b-a55b:free --no-chat --agent minion-brief
python3 run_with_openrouter.py run-real brief-or-1
```

Unit tests (no model): `.venv/bin/python -m pytest tests/ -q` (4 passed).

## Building Blocks Tested

See `docs/BUILDING_BLOCKS.md` in the repo. In short:

- **Agent execution:** works — echo turns and the real-model run both
  complete with durable sessions in SQLite.
- **Tools:** work — all three tools tested at unit level and driven by
  the model in the live run.
- **Sessions:** work — 6 sessions, 17 messages, 133 events persisted.
- **Permissions:** work — approval callback exercised live; read-only
  tools exempt as documented.
- **Memory:** partially observed — `memory.context.built` and
  `memory.capture.result` events fired, but `memory_records` /
  `memory_vectors` stayed at 0 rows.
- **Models/providers:** OpenRouter free works end to end; Z.ai free
  failed (429 rate limits + task-context guard refusal); local Ollama
  0.5B on a 4k context cannot run the agent loop (context shift, HTTP
  500).
- **Diagnostics:** `openminion status readiness` and `agent ls` work;
  cold start (~20 s for an echo turn) dominates short runs.

## What We Learned

See `docs/WHAT_WE_LEARNED.md`. Headlines:

1. Echo mode is honest but cannot prove tool use — a scripted-model
   provider would help.
2. Cold start dominates short runs.
3. Session persistence works out of the box.
4. The approval path works but has no scripted example in the docs.
5. Free-model paths (OpenRouter `:free`) are not signposted for builders.
6. The submission repository URL is still missing six weeks after
   kickoff.
7. **Bug (reproducible):** `httpx.Client(trust_env=True)` crashes with
   `InvalidURL` when `NO_PROXY` contains IPv6 literals — every provider
   call fails before any request is sent. Minimal repro in
   `repro_ollama.py`; workaround is unsetting `NO_PROXY`.
8. A 0.5B model on a 4k context cannot run the loop.
9. **Memory capture runs but persists nothing** (0 rows after the
   real-model run).

## Bug report (bonus consideration)

- **Bug:** OpenMinion provider HTTP client crashes at construction when
  `NO_PROXY` contains IPv6 literals (`[::1]`, `[fd8b:4f84:7d32:99::1]`).
- **Repro:** `repro_ollama.py` in the repo (minimal, no key needed).
- **Expected:** provider calls reach the model endpoint.
- **Actual:** `httpx.InvalidURL: Invalid port: ':1]'` at client
  construction; no HTTP request is ever made.
- **Workaround:** unset `NO_PROXY`/`no_proxy` + proxy vars
  (both driver scripts do this).
- **Suggested fix:** `trust_env=False` for local providers, or sanitize
  `NO_PROXY` before client construction.
- **Status:** report written here; fix PR to follow after team
  acknowledgement (per the hackathon's bug-fix bonus rules).

## Checklist

- [x] Public source repository and README with setup and run instructions
- [x] Short explanation of the OpenMinion SDK workflow (above + README)
- [x] One working example and a 1–5 minute demo video (100 s)
- [x] Building Blocks Tested note (`docs/BUILDING_BLOCKS.md`)
- [x] What We Learned note (`docs/WHAT_WE_LEARNED.md`)
- [ ] PR to the dedicated Hackathon #5 repository — **blocked: URL not
  published yet**
