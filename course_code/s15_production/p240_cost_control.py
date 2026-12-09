# Prompt #240 - Caching, cheaper models and limits
# Three questions: an easy one (twice) and a harder one.

import time

from langchain.agents.middleware import (ModelCallLimitMiddleware,
                                         ToolCallLimitMiddleware)
from langchain.chat_models import init_chat_model
from langchain_core.caches import InMemoryCache
from langchain_core.callbacks import get_usage_metadata_callback
from langchain_core.globals import set_llm_cache

from lumen_app import build_agent

# US dollars per million tokens (input, output), December 2026: check them.
PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00)}

set_llm_cache(InMemoryCache())  # 1. the same question twice: pay once
limits = [ModelCallLimitMiddleware(run_limit=4, exit_behavior="end"),
          ToolCallLimitMiddleware(run_limit=3)]  # 3. no runaway loops
cheap = build_agent(init_chat_model("anthropic:claude-haiku-5-5",
                                    max_tokens=300), middleware=limits)
strong = build_agent(init_chat_model("anthropic:claude-sonnet-5-5",
                                     max_tokens=800), middleware=limits)


def pick_agent(question: str):  # 2. the cheapest model that is good enough
    hard = len(question) > 80 or "recommend" in question.lower()
    return strong if hard else cheap


def dollars(usage_by_model: dict) -> float:
    total = 0.0
    for name, usage in usage_by_model.items():
        if usage.get("total_cost") == 0:  # a cache hit: nothing was paid
            continue
        price_in, price_out = next(p for m, p in PRICES.items()
                                   if name.startswith(m))
        total += (usage["input_tokens"] * price_in
                  + usage["output_tokens"] * price_out) / 1_000_000
    return total


for question in ["When do you open on Sunday?", "When do you open on Sunday?",
                 "Recommend a book like Dune for my dad, who loves history."]:
    start = time.perf_counter()
    with get_usage_metadata_callback() as usage:
        result = pick_agent(question).invoke({"messages": [("user", question)]})
    seconds = time.perf_counter() - start
    cost = dollars(usage.usage_metadata)
    models = list(usage.usage_metadata)
    print(f"{seconds:4.2f} s  ${cost:.5f}  {models}  {question}")
