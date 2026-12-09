# Prompt #123 - Counting and logging tool calls
# Run prompt: "What is (2 + 3) x (4 + 5)?"

import logging
from collections import Counter

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain.tools import tool

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("agent")


@tool
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b


@tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


class ToolStats(AgentMiddleware):
    """A class middleware can keep data between calls, such as counters."""

    def __init__(self):
        super().__init__()
        self.counts = Counter()

    def wrap_tool_call(self, request, handler):
        call = request.tool_call  # {"name": ..., "args": ..., "id": ...}
        self.counts[call["name"]] += 1
        log.info("tool %s %s", call["name"], call["args"])
        return handler(request)

    def after_agent(self, state, runtime):
        log.info("run finished, tool calls: %s", dict(self.counts))


stats = ToolStats()
agent = create_agent("anthropic:claude-haiku-5-5", tools=[add, multiply],
                     middleware=[stats])
result = agent.invoke({"messages": [("user", "What is (2 + 3) x (4 + 5)?")]})
print(result["messages"][-1].text)
print("total tool calls:", sum(stats.counts.values()))
