# Prompt #224 - Recording and replaying responses
# Run prompt: "Give me a two-word slogan for a bookshop."

import hashlib
import json
import time
from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain_core.caches import BaseCache
from langchain_core.globals import set_llm_cache
from langchain_core.messages import messages_from_dict, messages_to_dict
from langchain_core.outputs import ChatGeneration

CASSETTE = Path(__file__).parent / "cassette.json"


class Cassette(BaseCache):
    """Records model answers in a JSON file and replays them next time."""

    def __init__(self, path: Path):
        self.path = path
        self.data = json.loads(path.read_text()) if path.exists() else {}

    def key(self, prompt: str, llm_string: str) -> str:  # prompt + settings
        return hashlib.sha256((prompt + llm_string).encode()).hexdigest()[:16]

    def lookup(self, prompt, llm_string):
        saved = self.data.get(self.key(prompt, llm_string))
        if saved is None:
            return None  # not recorded yet: LangChain calls the model
        return [ChatGeneration(message=m) for m in messages_from_dict(saved)]

    def update(self, prompt, llm_string, return_val):
        messages = [generation.message for generation in return_val]
        self.data[self.key(prompt, llm_string)] = messages_to_dict(messages)
        self.path.write_text(json.dumps(self.data, indent=2))

    def clear(self, **kwargs):
        self.data = {}


set_llm_cache(Cassette(CASSETTE))
model = init_chat_model("anthropic:claude-haiku-5-5")

for run in [1, 2]:
    start = time.perf_counter()
    answer = model.invoke("Give me a two-word slogan for a bookshop.")
    print(f"run {run}: {answer.text!r} in {time.perf_counter() - start:.2f} s")
print("recorded answers:", len(json.loads(CASSETTE.read_text())))
