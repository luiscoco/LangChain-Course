# Prompt #110 - stream_mode="messages"
# Run prompt: "What is (3 + 4) x 5? Explain in two sentences."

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


agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[add, multiply],
    system_prompt="Always use the tools for arithmetic. Before each tool call, "
                  "say in a few words what you are about to do.")
question = {"messages": [
    ("user", "What is (3 + 4) x 5? Explain in two sentences.")]}

# "messages": every token as it is generated, plus metadata about its source.
for token, metadata in agent.stream(question, stream_mode="messages"):
    if metadata["langgraph_node"] == "tools":
        print(f"\n[tool {token.name} -> {token.content}]")
    elif token.text:
        print(token.text, end="", flush=True)  # the words appear one by one
print()
