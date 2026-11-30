# Cortensor Hackathon #5 — Research notes

Stage 1, 30 Nov 2026. Sources checked live this day; DoraHacks page crawl was
45 days old (15 Oct 2026) but the Cortensor docs page was crawled fresh the
same day and the numbers match.

## The hackathon

- Page: https://dorahacks.io/hackathon/2418/detail
- Docs mirror: https://docs-v2.cortensor.network/ecosystem/hackathon-5/
- What: a builder round for **Cortensor Mainnet Full Alpha**. Build a small,
  working agent with the **OpenMinion 0.1 Python SDK**, show it running, and
  tell the team what worked, what broke, and what should improve.
- Kickoff: 16 Oct 2026. Build period: 16 Oct–18 Dec 2026.
- **Submission deadline: 18 Dec 2026** (DoraHacks event window ends
  19 Dec 2026 07:59 UTC = **19 Dec 14.59 WIB** — the DoraHacks cutoff is the
  one that binds).
- Evaluation & winner announcement: TBD.
- Field: **4 hackers recorded** (29 Nov 2026) — the quietest field of all
  open DoraHacks bounties surveyed that day.
- Solo allowed. A simple agent that works reliably can do well; no polished
  frontend, multi-agent system, or production deployment required.

## Prizes (USD value, paid in $COR equivalent)

| Place | Total | Liquid $COR upfront | $COR, 1-month staking lock |
|---|---|---|---|
| 1st | $500 | $250 | $250 |
| 2nd | $300 | $150 | $150 |
| 3rd | $200 | $100 | $100 |
| 4th | $100 | $50 | $50 |
| 5th | $50 | $25 | $25 |

Total pool **$1,150**. Awards are discretionary — meeting the requirements
does not guarantee a prize; tiers may be left unawarded. One payout
recipient per winning project. Cortensor will publish the pool, $COR
conversion method, payout timing, and wallet instructions before kickoff
(that publication was not found on the pages checked — see BLOCKERS.md).

## What to build

An agent or agent-powered application that:

1. uses the OpenMinion 0.1 Python SDK as a meaningful part of its runtime;
2. completes one useful, repeatable workflow;
3. shows a real model-backed run in a short demo; and
4. identifies the OpenMinion building blocks tested, including bugs or
   rough edges found.

Suggested ideas: research brief agent, documentation assistant, issue
triage agent, release assistant, QA helper, monitoring agent, or a clear
OpenMinion starter project. Useful tools, multi-step workflows, human
approval, memory, scheduling, and delegation are welcome — choose what
helps the project, not complexity for its own sake.

**Our choice: a research-brief agent (`minion-brief`).** It reads a file of
raw dated notes and produces a short structured brief (per-day totals + top
highlights) as a Markdown file. It exercises agent execution, structured
tools (read-only + write), sessions, and the action-policy confirmation
path — the building blocks the hackathon explicitly wants tested — in one
small, repeatable workflow.

## How to participate

1. Fork, clone, and star the official repo: https://github.com/OpenMinion/openminion
2. Follow OpenMinion and Cortensor on GitHub and X.
3. Build and test. Run the agent with a real model. Test Portal too if you
   have access.
4. **Submit a PR** linking the public project and materials to the dedicated
   Hackathon #5 repository. **The repository URL will be added before
   kickoff — it was still not on the docs page on 30 Nov 2026** (see
   BLOCKERS.md; ask in the Cortensor Discord).
5. Share a **1–5 minute demo video** showing the agent running and its result.
6. Join the Cortensor Discord for announcements, questions, and access
   coordination.

### Submission checklist (PR must include)

- Public source repository + README with setup and run instructions.
- Short explanation of the OpenMinion SDK workflow.
- One working example + 1–5 minute demo video.
- **Building Blocks Tested** note: what was used, what worked, what did not.
- **What We Learned** note with actionable product feedback.
- For a bug: reproduction steps, expected vs actual, safe evidence
  (screenshot / request ID). Security-sensitive findings privately.

## Evaluation weights

| Criterion | Weight |
|---|---|
| Working functionality and useful outcome | 25% |
| Meaningful OpenMinion SDK usage | 20% |
| Reproducibility and demo quality | 20% |
| Building-block findings and improvement feedback | 25% |
| Relevance to Cortensor builder workflows | 10% |

Bonus consideration: useful Portal/Gemma4 testing, substantive fix PRs,
reusable tools, tests, documentation improvements. Portal access is NOT
required for the core score.

Bug-fix bonus: report an original reproducible bug → wait for the team to
acknowledge it and confirm a fix is in scope → submit a substantive fix PR.
A bug report without a fix PR does not qualify for the bonus.

## Portal and Gemma4

- Portal is a hosted path to Cortensor-backed inference; **optional for
  qualification** while access and capacity are limited. No penalty for
  participants without access.
- Gemma4 testing needs coordination with the hackathon team and depends on
  capacity.
- Portal is experimental: can be slow/unstable, requests are not retried,
  two simultaneous requests on the same session can surface
  `router_v4_correlation_mismatch` as a 502. Needs `CORTENSOR_API_KEY`.

## OpenMinion 0.1 Python SDK

- Package: `openminion` 0.1.x (installed **0.1.24** on 30 Nov 2026),
  Python 3.11+. Repo: https://github.com/OpenMinion/openminion
  (69 stars, 65 forks, Apache-2.0). Docs: https://www.openminion.com
- Install: `pipx install openminion`, `uv tool install openminion`, or
  `python3.11 -m pip install openminion`.
- Surfaces: CLI, Python API, local HTTP API, daemon-backed execution.
  One shared runtime; durable local sessions, conversations, threads,
  runs, artifacts, memory records; structured tools with policy-gated
  execution; diagnostics, logs, inspection, OpenTelemetry-ready traces.
- Python quickstart (from the repo README):
  ```python
  from openminion import Agent, ProviderError, tool

  @tool(min_scope="READ_ONLY", idempotent=True)
  def lookup_order(order_id: str) -> str:
      return f"order {order_id}: ready"

  with Agent(instructions="Answer briefly.",
             tools=[lookup_order],
             session_id="customer-42") as agent:
      result = agent.run("Check order A-104")
  ```
- Providers (from `openminion setup --list-providers --json`, 30 Nov 2026):
  OpenAI (`OPENAI_API_KEY`, gpt-4.1-mini), Anthropic, OpenRouter, Ollama
  (local, no key, llama3.1), Cerebras, Groq, Cortensor Portal
  (`CORTENSOR_API_KEY`, oss-20b), Cortensor Router (gpt-oss-20b), MiniMax,
  Kimi, Z.ai, DeepSeek, Qwen/DashScope, Gemini, xAI, Mistral, Together,
  custom OpenAI/Anthropic-compatible endpoints.
- Echo provider: `openminion config init --provider echo` — credential-free
  demo; exercises config, storage, sessions, CLI plumbing only. **Does not
  call a model and does not prove provider-backed task quality.**
  Readiness reports label this state `demo`, not `ready`.
- Action policy: default `mode=auto`, `default_action=require_confirm`,
  `allow_read_only_without_prompt=true`. A bare `@tool` is treated as a
  write and is confirmed first; `min_scope="READ_ONLY"` tools run without
  confirmation. Per-agent bypass: `agents.<id>.action_policy.mode=bypass`.
- What OpenMinion does NOT provide (per README): finished walk-away
  autonomy, a hosted control plane, provider-backed certification proof
  without configured credentials and an approved run window.

## Known competitors (public entries spotted)

- **Daily Financial Agent** (Siven-cyber): Telegram finance agent, income/
  expense tracking in EN/ID, USD/IDR. YouTube demo + Telegram bot live.
  Repo: https://github.com/Siven-cyber/daily-financial-agent (link truncated
  in search results; verify before citing).
- **Emberfall release agent** (junye510): OpenMinion 0.1.24 agent that
  prepares a ship decision for Emberfall (twin-stick survival game). No
  frontend, no multi-agent setup. Notably ran a real-model run with
  **glm-4.7-flash via a bigmodel.cn key** (Zhipu, OpenAI-compatible).
  Repo: https://github.com/junye510/emberfall-release-agent
- **Go-Live Gate** (DesignMaster-Solutions/golive-gate, HackerNoon 13 Nov):
  multi-agent website launch validator — Investigator (3 read-only tools),
  Judge (pydantic-validated `GoLiveReport`), Publisher (`save_report` marked
  `dangerous=True`, human approval callback). Ran on a **free open-weight
  model via OpenRouter** (`nvidia/nemotron-3-ultra-550b-a55b:free`) and is
  set up for Cortensor Portal. 2-minute demo video. Their published
  findings (to verify against our own runs, not to copy): read-only tools
  still asked for confirmation, and the first request of every turn was an
  automatic memory extractor carrying the whole system prompt but exposing
  only one tool (`submit_output`).
  Repo: https://github.com/DesignMaster-Solutions/golive-gate

### Free-model paths for a real model-backed run (no paid key needed)

Both need a free signup + API key — a user action, not done in stage 1:

- **Z.ai (Zhipu)**: `glm-4.7-flash` is free, supports function calling and
  structured output. OpenMinion `zai` preset (default is paid `glm-5.2`,
  so pass the model explicitly): `openminion setup --provider zai --model
  glm-4.7-flash`, key env `ZAI_API_KEY`. Proven by the Emberfall entry.
- **OpenRouter `:free` models**: e.g. `nvidia/nemotron-3-ultra-550b-a55b:free`
  (used by Go-Live Gate). Key env `OPENROUTER_API_KEY`; `:free` models need
  no payment method.
- **Ollama (local)**: no key at all, but needs the Ollama binary + a pulled
  model and enough RAM (see BLOCKERS.md).

Takeaway: the field is small but real; at least two entries already show a
real model-backed run. Our edge is a tight, reproducible workflow plus
thorough building-block findings (25% of the score is feedback quality).

## Terms & notes

- Mainnet Full Alpha uses controlled access; product/model availability may
  change.
- Keep secrets and private data out of public submissions.
- Cortensor may require identity/eligibility checks for prize distribution.
- OpenMinion itself offers no token or staking program — the staking lock is
  part of the Cortensor hackathon prize only.
- AI-assisted development is allowed, but participants must be able to
  explain and demonstrate what they built.
