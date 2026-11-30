# Building Blocks Tested

What the prototype exercised, what worked, and what did not. Finalized
30 Nov 2026 after the real model-backed run (session `brief-or-1`,
OpenRouter free).

## Agent execution

- **Worked (echo provider).** `Agent(tools=[...], session_id=...)` +
  `agent.run(prompt)` completes and returns `result.text` + `result.session_id`.
  Two turns ran: smoke test (`hello_tool`, session `smoke-1`) and the brief
  agent (session `brief-demo-1`).
- **Worked (real model).** Session `brief-or-1` (30 Nov 2026 ~10.28 WIB,
  `nvidia/nemotron-3-ultra-550b-a55b:free` via OpenRouter): the model drove
  the tool loop — `read_notes`, `count_entries`, `write_brief` were all
  called, the brief was written to `out/brief.md` (9 entries, 24–29 Nov
  2026), and the run completed with `run.completed` in the event log
  (15 events, 2 messages for the session).

## Tools (structured, policy-gated)

- **Worked (unit level).** All three tools pass tests without a model
  (`pytest tests/`: 4 passed):
  - `read_notes` (READ_ONLY, idempotent) reads the notes file.
  - `count_entries` (READ_ONLY, idempotent) returns deterministic per-day
    counts as JSON (`{"days": {...}, "total": 9}` for the seed data).
  - `write_brief` (write scope) writes the brief file; refuses paths
    outside the project root (`ValueError`).
- **Registered but not invoked.** The session metadata in
  `.openminion/state/openminion.db` records the turn tool allowlist
  (`read_notes,count_entries,write_brief`) — the runtime registered the
  tools for the turn; echo just never invoked them.
- **Worked (real model).** The write-tool confirmation path was exercised
  in session `brief-or-1`: one approval was requested for `write_brief`
  (context `call-a6cef492-28b0-4e19-b615-37130826b166`) and auto-approved
  by the logging callback in `run_real.py`; the write then succeeded and
  `out/brief.md` exists. Read-only tools were not prompted, as the
  default policy promises (`allow_read_only_without_prompt=true`).

## Sessions

- **Worked.** Sessions are durable in SQLite
  (`.openminion/state/openminion.db`): 6 sessions, 17 messages, 133 events
  after the echo turns plus the real-model run. `smoke-1` and
  `brief-demo-1` both `active`, with inbound prompt + outbound reply
  stored per session; `brief-or-1` added 15 events and 2 messages.
- **Not tested yet.** Resuming a session in a second process and having
  the agent refer back to the previous brief (memory across runs).

## Memory

- **Observed (real model).** The memory pipeline ran during
  `brief-or-1`: the event log shows `memory.context.built`,
  `memory.capture.result`, and `knowledge_graph.query.*` events. But
  `memory_records` and `memory_vectors` are still 0 rows after the run —
  the capture produced no persisted records. No `submit_output` tool call
  (the automatic-memory-extractor first request reported by the Go-Live
  Gate entry) was observed in this run. Open question for the team:
  what does `memory.capture.result` persist, if anything, in a one-shot
  run?

## Models / providers

- **Worked.** `openminion setup --list-providers --json` lists 20
  providers with credential env vars and default models. Echo config init
  works (`openminion config init --provider echo`).
- **Worked (local model, direct call).** Ollama 0.40.19 + `qwen2.5:0.5b`
  answers a direct `/api/generate` call (`Hello world!`, ~4.7 s total,
  ~3.8 s model load). The Ollama adapter reaches the server: the first
  agent decide call completed in 39 s.
- **Broke (agent loop on the 0.5B model).** The second decide call ran
  8m50s and failed with HTTP 500; the server log shows `slot context
  shift` (n_discard = 2045) — the 4096-token context filled up and the
  request died. The turn never completed, no tool was called, no brief
  was written. Conclusion: a 0.5B model on a 4k context window is too
  small for the OpenMinion agent loop. See BLOCKERS.md.
- **Broke (reproducible, environment-dependent).** The provider HTTP
  client (`httpx.Client(trust_env=True)`) crashes at construction with
  `httpx.InvalidURL: Invalid port: ':1]'` when `NO_PROXY` contains IPv6
  literals (`[::1]`, …). No HTTP request is ever made. Workaround: unset
  `NO_PROXY`/`no_proxy` + proxy vars for local runs. Repro:
  `repro_ollama.py`. Candidate for the hackathon bug-fix bonus (stage 2).
- **Worked (real model, OpenRouter free).** Session `brief-or-1`
  (30 Nov 2026): `nvidia/nemotron-3-ultra-550b-a55b:free` through
  OpenRouter answered every request, called all three tools, and finished
  the run in ~1 minute end to end. Cost $0. Free-tier limits: 20
  req/min, 50/day. Setup: `openminion setup --provider openrouter
  --model nvidia/nemotron-3-ultra-550b-a55b:free` (see `run_real.py`,
  `run_with_openrouter.py`).
- **Broke (real model, Z.ai free).** Three attempts failed: session
  `brief-real-1` was refused by the SDK task-context guard ("I could not
  safely update the task conditions" — the model answered in plain text,
  no tool call, no `task_update`); `brief-real-2` and `brief-real-3`
  hit Z.ai 429 rate limits. Direct probes: plain chat with
  `glm-4.7-flash` works, but tool-calling requests get 429 code 1305
  "service may be temporarily overloaded"; non-flash models get 429 code
  1113 "Insufficient balance or no resource package". Only
  `glm-4.7-flash` is free and its free quota is congested. Z.ai is kept
  as a fallback (`run_with_zai.py`).
- **Not tested yet.** Cortensor Portal, or a larger local model.

## Diagnostics / inspection

- **Worked.** `openminion status readiness` reports policy mode and
  channel state; `openminion agent ls` lists agents (empty when no daemon
  runs — one-shot Python runs do not leave a daemon behind).
- **Rough edge (observed).** A trivial echo turn takes ~20 s wall-clock
  while the session timestamps span ~1.3 s — most of the time is
  interpreter + package import/startup, not the turn itself. Worth
  reporting: cold-start latency dominates short runs.

## Permissions

- **Worked (config level).** Default policy `mode=auto`,
  `default_action=require_confirm`, `allow_read_only_without_prompt=true`.
  Read-only tools are declared with `min_scope="READ_ONLY",
  idempotent=True`; the write tool is a bare `@tool` (write scope).
- **Worked (live).** Session `brief-or-1` exercised the approval callback
  (`agent.run(..., approval_callback=...)`,
  `Callable[[str, dict, str], bool]`): one `write_brief` approval was
  requested and auto-approved by the logging callback in `run_real.py`;
  read-only tools were not prompted. A documented non-interactive
  approval-callback example is still missing from the getting-started
  docs — the interactive `/permissions` flow and the config-file bypass
  are the only ones shown.

## Not used in this prototype

Delegation, skills, tasks/scheduling, MCP, A2A, HTTP API, daemon-backed
execution, streaming (`run_stream`), handoffs/subagents. The hackathon
rewards focus over complexity; these are out of scope unless the workflow
needs them.
