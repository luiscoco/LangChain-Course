# Prompt #47 - InMemoryRateLimiter and caching
# Run prompts: "Fun fact number 1/2/3 about octopuses." then the same question twice

import time

from langchain.chat_models import init_chat_model
from langchain_core.caches import InMemoryCache
from langchain_core.globals import set_llm_cache
from langchain_core.rate_limiters import InMemoryRateLimiter

# 1. Rate limiter: at most one request every 2 seconds
limiter = InMemoryRateLimiter(requests_per_second=0.5)
model = init_chat_model("anthropic:claude-haiku-5-5", rate_limiter=limiter)

start = time.perf_counter()
for n in range(1, 4):
    model.invoke(f"Fun fact number {n} about octopuses. One sentence.")
    print(f"call {n} done at {time.perf_counter() - start:.1f} s")

# 2. Cache: the same question twice is answered from memory the second time
set_llm_cache(InMemoryCache())
fast = init_chat_model("anthropic:claude-haiku-5-5")  # no rate limiter
for attempt in ("first", "second"):
    start = time.perf_counter()
    fast.invoke("What is the capital of Australia?")
    print(f"{attempt} call: {time.perf_counter() - start:.2f} s")
