"""Minimal repro: call the Ollama adapter directly and print full traceback."""
import json
import traceback

from openminion.modules.llm.providers.ollama.adapter import ollama_provider
from openminion.modules.llm.schemas import LLMRequest, Message

cfg = json.load(open(".openminion/agents-ollama.json"))
config = dict(cfg["providers"]["ollama"])
config["__env__"] = dict(__import__("os").environ)

req = LLMRequest(
    messages=[Message(role="user", content="Reply with exactly: hello world")],
    model="qwen2.5:0.5b",
    temperature=0.2,
    max_output_tokens=8,
)
try:
    resp = ollama_provider().complete(req, config)
    print("OK:", resp.output_text[:200])
except Exception:
    traceback.print_exc()
