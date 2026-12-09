# Prompt #102 - Reading the agent result
# Run prompt: "Recommend a book about space and tell me its price."

from langchain.agents import create_agent
from langchain.messages import AIMessage, ToolMessage
from langchain.tools import tool

BOOKS = {"Cosmos": ("space", 14.90), "The Martian": ("space", 11.50)}


@tool
def search_books(topic: str) -> str:
    """Find book titles about a topic, such as space or history."""
    return ", ".join(t for t, (tp, _) in BOOKS.items() if tp == topic) or "None."


@tool
def get_price(title: str) -> str:
    """Get the price of one book, in euros."""
    return f"{BOOKS[title][1]:.2f} EUR" if title in BOOKS else "Unknown title."


agent = create_agent("anthropic:claude-haiku-5-5",
                     tools=[search_books, get_price])
result = agent.invoke({"messages": [
    ("user", "Recommend a book about space and tell me its price.")]})

# The result is the final STATE of the agent: a dict with every message.
print("keys:", list(result))
messages = result["messages"]
print("answer:", messages[-1].text)

tool_calls = [c["name"] for m in messages if isinstance(m, AIMessage)
              for c in m.tool_calls]
model_calls = sum(isinstance(m, AIMessage) for m in messages)
tokens = sum(m.usage_metadata["total_tokens"] for m in messages
             if isinstance(m, AIMessage) and m.usage_metadata)
print("tools used:", tool_calls)
print("tool results:",
      [m.content for m in messages if isinstance(m, ToolMessage)])
print(f"model calls: {model_calls}, tokens: {tokens}")
