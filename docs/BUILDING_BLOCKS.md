# Building Blocks Tested (draft — stage 1)

What the prototype exercised, what worked, and what did not. To be
finalized after the real model-backed run (stage 2).

## Agent execution

- **Worked (echo provider).** `Agent(tools=[...], session_id=...)` +
  `agent.run(prompt)` completes and returns `result.text` + `result.session_id`.
  Two turns ran: smoke test (`hello_tool`, session `smoke-1`) and the brief
  agent (session `brief-demo-1`).
- **Not proven yet.** Whether the model actually drives the tool loop
  (echo never calls tools). Needs a real model (see BLOCKERS.md).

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
- **Not tested yet.** The write-tool confirmation path in a live turn
  (default policy `require_confirm`). The Python API exposes
  `agent.run(..., approval_callback=...)` with signature
  `Callable[[str, dict, str], bool]` — stage 2 will pass a logging
  callback that records each approval request and auto-approves, so the
  confirmation behavior is observed and recorded instead of blocking.

## Sessions

- **Worked.** Sessions are durable in SQLite
  (`.openminion/state/openminion.db`): 2 sessions, 4 messages, 28 events
  after the two echo turns. `smoke-1` and `brief-demo-1` both `active`,
  with inbound prompt + outbound reply stored per session.
- **Not tested yet.** Resuming a session in a second process and having
  the agent refer back to the previous brief (memory across runs).

## Memory

- **Not tested yet.** `memory_records` / `memory_vectors` tables exist but
  are empty (0 rows) after echo turns. Stage 2: check whether a real-model
  run writes memory records, and whether the "automatic memory extractor"
  first-request behavior reported by the Go-Live Gate entry reproduces
  here.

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
- **Not tested yet.** Any hosted provider call (no key in the environment),
  Cortensor Portal, or a larger local model.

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
- **Not tested yet.** Live confirmation prompting / approval callback
  behavior (stage 2).

## Not used in this prototype

Delegation, skills, tasks/scheduling, MCP, A2A, HTTP API, daemon-backed
execution, streaming (`run_stream`), handoffs/subagents. The hackathon
rewards focus over complexity; these are out of scope unless the workflow
needs them.
