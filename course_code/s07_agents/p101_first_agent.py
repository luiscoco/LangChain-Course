# Prompt #101 - create_agent with a model and tools
# Run prompt: "Recommend a book about space and tell me its price."

from langchain.agents import create_agent
from langchain.tools import tool

BOOKS = {
    "Cosmos": {"topic": "space", "price": 14.90},
    "The Martian": {"topic": "space", "price": 11.50},
    "Sapiens": {"topic": "history", "price": 16.00},
}


@tool
def search_books(topic: str) -> str:
    """Find book titles about a topic, such as space or history."""
    found = [title for title, book in BOOKS.items() if book["topic"] == topic]
    return ", ".join(found) or "No books found."


@tool
def get_price(title: str) -> str:
    """Get the price of one book, in euros."""
    book = BOOKS.get(title)
    return f"{book['price']:.2f} EUR" if book else "Unknown title."


# The model, the tools and the loop from Lecture 45: all in one call.
agent = create_agent("anthropic:claude-haiku-5-5",
                     tools=[search_books, get_price])

question = "Recommend a book about space and tell me its price."
result = agent.invoke({"messages": [{"role": "user", "content": question}]})
print(result["messages"][-1].text)
