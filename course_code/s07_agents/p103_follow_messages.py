# Prompt #103 - Following the messages of a run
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
result = agent.invoke({"messages": [("user", "What is (3 + 4) x 5?")]})

# Print the run step by step: who said what.
for step, message in enumerate(result["messages"], start=1):
    kind = type(message).__name__.removesuffix("Message")
    if getattr(message, "tool_calls", None):
        calls = ", ".join(f"{c['name']}{tuple(c['args'].values())}"
                          for c in message.tool_calls)
        print(f"{step}. {kind:<6} asks for {calls}")
    else:
        print(f"{step}. {kind:<6} {message.text}")
