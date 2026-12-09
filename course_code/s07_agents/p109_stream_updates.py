# Prompt #109 - stream_mode="updates"
# Run prompt: "What is (3 + 4) x 5?"

from langchain.agents import create_agent
from langchain.tools import tool


@tool
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b


@tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


agent = create_agent("anthropic:claude-haiku-5-5", tools=[add, multiply])

# "updates": one chunk after each step, as soon as that step is done.
for chunk in agent.stream({"messages": [("user", "What is (3 + 4) x 5?")]},
                          stream_mode="updates"):
    for step, update in chunk.items():  # step is "model" or "tools"
        message = update["messages"][-1]
        if getattr(message, "tool_calls", None):
            print(f"[{step}] wants {message.tool_calls[0]['name']}")
        else:
            print(f"[{step}] {message.text}")
