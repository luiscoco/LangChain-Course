# Prompt #105 - system_prompt
# Run prompt: "Do you have The Martian?" (once without, once with a system prompt)

from langchain.agents import create_agent
from langchain.tools import tool

STOCK = {"The Martian": 3, "Cosmos": 0}


@tool
def check_stock(title: str) -> str:
    """Get how many copies of a book are in the shop."""
    return f"{STOCK.get(title, 0)} copies"


SYSTEM = """You are the assistant of Lumen Books, a small bookshop.
- Always check the stock with the tool before you answer.
- Answer in one or two short sentences.
- Prices are in euros."""

question = {"messages": [("user", "Do you have The Martian?")]}
for prompt in [None, SYSTEM]:
    agent = create_agent("anthropic:claude-haiku-5-5", tools=[check_stock],
                         system_prompt=prompt)
    answer = agent.invoke(question)["messages"][-1].text
    print("WITH" if prompt else "WITHOUT", "system prompt:\n ", answer, "\n")
