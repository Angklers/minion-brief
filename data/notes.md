# Research notes (seed data for the brief agent)

## 2026-11-24

- Cortensor Hackathon #5 build period is open; deadline 18 Dec 2026.
- OpenMinion 0.1.24 is the current PyPI line; Python 3.11+ required.

## 2026-11-25

- Read the hackathon rules: prizes $500 / $300 / $200 / $100 / $50, paid in
  $COR, 50% liquid upfront and 50% in a one-month staking lock.
- Submission is a PR to a dedicated Hackathon #5 repository (URL not
  published yet).

## 2026-11-26

- OpenMinion providers include OpenAI, Groq, DeepSeek, Z.ai, MiniMax,
  Ollama (local, no key), and Cortensor Portal (needs CORTENSOR_API_KEY).
- Echo provider gives a credential-free demo but calls no model.

## 2026-11-27

- Evaluation weights: working functionality 25%, SDK usage 20%,
  reproducibility/demo 20%, findings & feedback 25%, relevance 10%.

## 2026-11-28

- Two public entries spotted: a Telegram finance agent and a game
  release agent (Emberfall) that ran glm-4.7-flash via bigmodel.cn.

## 2026-11-29

- Decided the prototype: a research-brief agent with three tools
  (read_notes, count_entries, write_brief) and a fixed session id.
