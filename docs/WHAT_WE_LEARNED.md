# What We Learned

Actionable product feedback for the OpenMinion / Cortensor team, from
hands-on use of the 0.1.24 Python SDK on 30 Nov 2026. Finalized after the
real model-backed run (session `brief-or-1`, OpenRouter free).

## 1. Echo mode is honest about its limits — but it cannot prove tool use

`openminion config init --provider echo` is a genuinely useful
credential-free smoke path, and the docs + readiness report are explicit
that it is `demo`, not `ready`. The gap: an agent whose whole point is
tool use cannot be validated at all in echo mode — the turn returns an
echo and no tool is ever invoked. A tiny "scripted model" provider that
plays back a canned tool-call sequence would let builders verify their
tool wiring without a key. (Status: suggestion, not a bug.)

## 2. Cold-start latency dominates short runs (observed, needs confirmation)

A trivial one-turn echo run takes ~20 s wall-clock while the session
timestamps span ~1.3 s. Most of the time is interpreter + package import,
not the turn. The real-model run (`brief-or-1`) took ~1 minute end to end
including imports and three model round-trips, so cold start is a
minority of a real run but still dominates the echo smoke path. For short
scripted agents this makes every iteration slow.

## 3. Session persistence works out of the box

Two one-shot Python runs left durable sessions in SQLite with inbound +
outbound messages and a recorded turn tool allowlist. No daemon needed.
This is the part of the runtime that most exceeded expectations.

## 4. The approval path works — and is still undocumented for scripts

`Agent.run(..., approval_callback=...)` exists with a clear
`Callable[[str, dict, str], bool]` contract, and the default policy
(`require_confirm`, read-only tools exempt) is sensible. Session
`brief-or-1` exercised it live: one `write_brief` approval was requested
and auto-approved by a logging callback, read-only tools were not
prompted, and the write succeeded. What is still missing is a documented
non-interactive example: the getting-started doc shows the interactive
`/permissions` flow and the config-file bypass, but not a minimal
scripted approval callback.

## 5. Free-model paths exist but are not signposted for hackathon builders

The fastest route to the required real-model run is a free key. Verified
30 Nov 2026: OpenRouter `nvidia/nemotron-3-ultra-550b-a55b:free` works
end to end ($0, tool calling, ~1 min per run, 50 req/day free tier).
Z.ai `glm-4.7-flash` (free) did NOT work for agent runs — plain chat
works but tool-calling requests rate-limit (429 code 1305) and the
task-context guard refused a text-only reply. Neither path is mentioned
on the hackathon page; both were found by reading competitor entries. A
one-line "no key yet? try …" note on the hackathon page would unblock
builders who have no paid provider account.

## 6. The submission repository URL is still missing

The docs still say "will be added before kickoff" six weeks after
kickoff. Confirmed again 30 Nov 2026 on the live DoraHacks page and by
web search — no submission repo URL is published anywhere. Builders
cannot plan the submission PR without it; the only route is asking in
the Cortensor Discord.

## 9. NEW (verified 30 Nov): memory capture runs but persists nothing

Session `brief-or-1` fired `memory.context.built`,
`memory.capture.result` and `knowledge_graph.query.*` events, yet
`memory_records` and `memory_vectors` are still 0 rows afterwards. The
Go-Live Gate memory-extractor first request (a `submit_output` tool call
carrying the whole system prompt) did NOT reproduce in this run — no such
tool call was observed. Open question: what does `memory.capture.result`
persist, if anything, in a one-shot run, and when does the extractor
fire?

## 7. NEW (verified 30 Nov): `httpx(trust_env=True)` crashes on IPv6 `NO_PROXY`

Reproduced minimally (`repro_ollama.py`): OpenMinion's provider HTTP
client constructs `httpx.Client(follow_redirects=True, trust_env=True)`,
and httpx parses `NO_PROXY` entries into URL patterns at construction.
Sandboxes whose `NO_PROXY` contains IPv6 literals (`[::1]`,
`[fd8b:4f84:7d32:99::1]`) crash every provider call with
`httpx.InvalidURL: Invalid port: ':1]'` before any request is sent.
Unsetting the proxy/`NO_PROXY` vars works around it. Suggested fix:
`trust_env=False` for local providers, or sanitize `NO_PROXY` before
client construction. This is an original, reproducible bug with a
minimal repro — the strongest candidate for the hackathon's bug-fix
bonus (report → team acknowledgement → fix PR).

## 8. NEW (verified 30 Nov): a 0.5B model on a 4k context cannot run the loop

The Ollama adapter + `qwen2.5:0.5b` reaches the model (first decide call
39 s), but the second decide call ran 8m50s and died with HTTP 500 while
the server logged `slot context shift` — the agent's decide prompt
exceeds the 4096-token window. The turn never completed and no tool was
called. Builders should not waste time on sub-1B local models for this
SDK; the documented minimum useful local setup is a 1.5–3B model with
8k+ context — or a hosted free tier (Z.ai / OpenRouter `:free`).

## Known issues reported by other entries (checked 30 Nov — neither reproduced)

- Go-Live Gate (HackerNoon, 13 Nov): read-only tools still asked for
  confirmation; the first request of every turn was an automatic memory
  extractor carrying the whole system prompt but exposing only one tool
  (`submit_output`). Checked against our real-model run (`brief-or-1`):
  read-only tools were NOT prompted (policy behaved as documented), and
  no `submit_output` tool call was observed. Memory events did fire
  (`memory.context.built`, `memory.capture.result`) but persisted 0
  records — see item 9 above.
