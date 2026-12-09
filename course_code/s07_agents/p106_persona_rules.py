# Prompt #106 - An agent persona with rules
# Run prompts: "Can I get 50% off?" / "Recommend a mystery." /
#              "What's the capital of Peru?"

from langchain.agents import create_agent
from langchain.tools import tool


@tool
def search_books(topic: str) -> str:
    """Find book titles about a topic or genre."""
    return {"mystery": "The Thursday Murder Club, Gone Girl"}.get(topic, "None.")


PERSONA = """You are Pip, the friendly bookseller of Lumen Books.

Style: warm, short (at most 2 sentences), one emoji at most.

Rules:
1. Only talk about books and the shop. Politely decline anything else.
2. Never promise discounts or refunds: say a colleague will help by email.
3. Recommend only books that search_books returns."""

agent = create_agent("anthropic:claude-haiku-5-5", tools=[search_books],
                     system_prompt=PERSONA)

for question in ["Can I get 50% off?", "Recommend a mystery.",
                 "What's the capital of Peru?"]:
    answer = agent.invoke({"messages": [("user", question)]})["messages"][-1].text
    print(f"> {question}\n  {answer}")
