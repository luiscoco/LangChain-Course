# Prompt #107 - response_format
# Run prompt: "Recommend a book about space under 13 euros."

from langchain.agents import create_agent
from langchain.tools import tool
from pydantic import BaseModel, Field

BOOKS = {"Cosmos": 14.90, "The Martian": 11.50, "Pale Blue Dot": 12.00}


@tool
def search_space_books() -> str:
    """List the space books in the shop, with prices in euros."""
    return ", ".join(f"{title} ({price:.2f})" for title, price in BOOKS.items())


class BookPick(BaseModel):
    """The book you recommend."""

    title: str
    price: float = Field(description="Price in euros")
    reason: str = Field(description="One short sentence")


agent = create_agent("anthropic:claude-haiku-5-5", tools=[search_space_books],
                     response_format=BookPick)

result = agent.invoke({"messages": [
    ("user", "Recommend a book about space under 13 euros.")]})

pick = result["structured_response"]  # a BookPick object, next to the messages
print(type(pick).__name__, "->", pick.title, f"{pick.price:.2f} EUR")
print("Why:", pick.reason)
