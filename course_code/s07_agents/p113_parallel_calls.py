# Prompt #113 - Parallel tool calls
# Run prompt: "Compare the delivery time to Lisbon, Oslo and Athens."

import time

from langchain.agents import create_agent
from langchain.tools import tool


@tool
def delivery_days(city: str) -> str:
    """Get the delivery time in days to one city."""
    time.sleep(1)  # a slow API
    return f"{city}: {len(city) % 4 + 2} days"


agent = create_agent("anthropic:claude-haiku-5-5", tools=[delivery_days])

start = time.perf_counter()
result = agent.invoke({"messages": [
    ("user", "Compare the delivery time to Lisbon, Oslo and Athens.")]})
seconds = time.perf_counter() - start

first = result["messages"][1]  # the model's first answer: the tool calls
print("tool calls in one message:", len(first.tool_calls))
print(f"tools ran in parallel: whole run {seconds:.1f} s")
print(result["messages"][-1].text)
