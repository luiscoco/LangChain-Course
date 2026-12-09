# Prompt #95 - Async tools
# Run prompt: "Check the delivery time to Lisbon, Oslo and Athens."

import asyncio
import time

from langchain.chat_models import init_chat_model
from langchain.tools import tool


@tool
async def delivery_days(city: str) -> str:
    """Get the delivery time in days to one city."""
    await asyncio.sleep(1)  # pretend this is a slow API call
    return f"{city}: {len(city) % 4 + 2} days"


async def main():
    model = init_chat_model("anthropic:claude-haiku-5-5")
    model_with_tools = model.bind_tools([delivery_days])
    ai_message = await model_with_tools.ainvoke(
        "Check the delivery time to Lisbon, Oslo and Athens.")
    print("tool calls in one message:", len(ai_message.tool_calls))

    start = time.perf_counter()
    # Run all tool calls at the same time with ainvoke and gather:
    results = await asyncio.gather(
        *(delivery_days.ainvoke(call) for call in ai_message.tool_calls))
    print([r.content for r in results])
    print(f"took {time.perf_counter() - start:.1f} s, not 3 s")


asyncio.run(main())
