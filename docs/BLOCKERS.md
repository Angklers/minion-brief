# Blockers (stage 1, 30 Nov 2026)

Honest list of what is not done yet and what it needs.

## 1. Real model-backed run — RESOLVED 30 Nov 2026 via OpenRouter free

Status: **done**. Session `brief-or-1` (30 Nov 2026 ~10.28 WIB) ran end to
end on `nvidia/nemotron-3-ultra-550b-a55b:free` via OpenRouter: the agent
called `read_notes`, `count_entries` and `write_brief`, one approval was
auto-approved, and `out/brief.md` was written (9 entries, 24–29 Nov 2026).
Key via `custom.openrouter` connector, passed to the run as a surrogate in
`OPENROUTER_API_KEY` by `run_with_openrouter.py`; free-tier limits are 20
req/min and 50/day. The Z.ai path was tried first and failed (see below);
it stays as a fallback.

What was checked before (stage 1):

- Environment has **zero** provider keys set (checked presence only for 16
  env vars: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY`,
  `GROQ_API_KEY`, `CEREBRAS_API_KEY`, `DEEPSEEK_API_KEY`, `GEMINI_API_KEY`,
  `CORTENSOR_API_KEY`, `MINIMAX_API_KEY`, `MOONSHOT_API_KEY`,
  `DASHSCOPE_API_KEY`, `TOGETHER_API_KEY`, `XAI_API_KEY`,
  `MISTRAL_API_KEY`, `ZAI_API_KEY`, `OPENAI_COMPATIBLE_API_KEY` — count 0).
  No key values were read, stored, or printed anywhere.
- Runcrate connector balance is $0 (verified 29 Nov 2026) — its paid chat
  endpoint refuses with 402, so it cannot back the run either.
- No Ollama binary or server existed on the VM.

Paths forward (stage 2, needs a user decision):

1. **Free Z.ai key (recommended, proven by a competitor).** Sign up at
   bigmodel.cn, create a `ZAI_API_KEY`, run with
   `openminion setup --provider zai --model glm-4.7-flash`. The Emberfall
   entry ran its real-model run exactly this way (glm-4.7-flash is free,
   supports function calling + structured output).
2. **Free OpenRouter key.** Sign up at openrouter.ai, create an
   `OPENROUTER_API_KEY`, use a `:free` model
   (e.g. `nvidia/nemotron-3-ultra-550b-a55b:free`, as used by the Go-Live
   Gate entry). No payment method needed for `:free` models.
3. **Cortensor Portal access.** Ask in the Cortensor Discord for
   `CORTENSOR_API_KEY` + Portal access, then
   `openminion setup --provider cortensor-portal`. Portal is experimental
   (slow/unstable, no retries, possible `router_v4_correlation_mismatch`
   502 on parallel requests).
4. **Local Ollama (tried, dead end on this VM).** Ollama 0.40.19 CLI
   installed 30 Nov 2026; `ollama serve` runs; `qwen2.5:0.5b` (397 MB)
   pulled. Direct generation works (`Hello world!` in ~4.7 s). BUT the
   agent loop does not complete with this model: the first decide call
   finished in 39 s, the second ran 8m50s and failed with HTTP 500 while
   the server log shows `slot context shift` — the 0.5B model's 4096-token
   context filled up (the agent's decide prompt with system prompt +
   tools + memory content exceeds it) and the request died. A 1.5–3B
   model with 8k+ context would be the next local attempt, but the VM
   has only ~330–500 MB RAM available, which rules it out. **Local
   Ollama is not a viable model path on this VM; use a free API key
   (paths 1–2 above) for the real-model run.**
5. **Reproducible SDK bug found (stage-2 bug-fix bonus candidate).**
   OpenMinion's provider HTTP client builds `httpx.Client(trust_env=True)`,
   which parses `NO_PROXY` at construction — and crashes with
   `httpx.InvalidURL: Invalid port: ':1]'` when `NO_PROXY` contains IPv6
   literals such as `[::1]` (standard in this sandbox: `[::1]`,
   `[fd8b:4f84:7d32:99::1]`, `[fd8b:4f84:7d32:99::2]`). Every provider
   call fails before any HTTP request is made. Reproduced minimally in
   `repro_ollama.py`. Workaround: run with `NO_PROXY`/`no_proxy` and the
   proxy vars unset. Likely fix: `trust_env=False` for local providers,
   or sanitize `NO_PROXY` before client construction. Do NOT file the
   fix PR in stage 1 — it needs the hackathon registration + team
   acknowledgement flow first (see RESEARCH.md, bug-fix bonus).

## 1b. Z.ai path — tried 30 Nov 2026, failed (fallback only)

Z.ai key connected and verified live (`custom.zai`; GET /models 200, chat
completion with `glm-4.7-flash` worked). But the real-model run failed 3x:
session `brief-real-1` was refused by the SDK task-context guard ("I could
not safely update the task conditions" — the model answered in plain text,
no tool call, no `task_update`); sessions `brief-real-2` and `brief-real-3`
hit Z.ai 429 rate limits. Direct probes ~10.06 WIB: plain chat with
`glm-4.7-flash` still works, but tool-calling requests get 429 code 1305
"service may be temporarily overloaded", and non-flash models (`glm-4.7`,
`glm-5.3-flash`) get 429 code 1113 "Insufficient balance or no resource
package" — only `glm-4.7-flash` is free and its free quota is congested.
Conclusion: Z.ai free is not reliable for agent runs right now; OpenRouter
free is the working path.

## 2. Submission repository URL — NOT PUBLISHED YET

The hackathon says: submit a PR to the dedicated Hackathon #5 repository,
"repository URL will be added before kickoff". Kickoff was 16 Oct 2026 and
the docs page still says that on 30 Nov 2026. **Action for stage 2: ask in
the Cortensor Discord** (and watch the DoraHacks page) for the submission
repo URL before preparing the PR.

## 3. Demo video — DONE 30 Nov 2026

`out/demo.mp4` (100 s, 1280x720, h264, 1.2 MB): plays back the real
`brief-or-1` terminal output, the brief the agent wrote, and what works vs
what is broken. Rendered with Remotion (composition `MinionBriefDemo` in
`~/workspace/remotion-test`). A plain screen capture would also satisfy
the requirement; the composed video was chosen because no terminal
emulator is installed on this VM.

## 4. Registration on DoraHacks — NOT DONE (deliberate)

Stage 1 is research + prototype only. The DoraHacks account (Angklers)
exists, but no registration/join click for hackathon 2418 has been made
and no submission PR has been opened. Stage 2: register on the hackathon
page, then submit the PR.

## 5. Prize payout details — NOT PUBLISHED YET

Cortensor said it will publish the $COR pool, conversion method, payout
timing, and wallet instructions before kickoff. Not found on the pages
checked 30 Nov 2026. Needed before any payout can be claimed; watch the
Discord/DoraHacks page.

## Not blockers

- SDK install: clean (`pip install openminion` → 0.1.24 on Python 3.12.3).
- Python version: 3.12.3 satisfies the 3.11+ requirement.
- No payment was made anywhere; no account was created; no key was stored.
