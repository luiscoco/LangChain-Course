# Prompt #205 - Structured results from subagents
# Run prompt: "Can I buy 5 copies of Dune for my book club?"

from langchain.agents import create_agent
from langchain.tools import tool
from pydantic import BaseModel

from shop_tools import search_books


class StockReport(BaseModel):
    title: str
    copies: int  # in all shops together
    shops: list[str]
    price_eur: float


catalogue_agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[search_books],
    response_format=StockReport,  # the subagent returns data, not prose
    system_prompt="Look up the book and report its stock.")


@tool
def check_stock(title: str) -> str:
    """Get stock and price of a book from the catalogue specialist."""
    result = catalogue_agent.invoke({"messages": [("user", title)]})
    report = result["structured_response"]
    print(f"  catalogue -> {report!r}")
    return report.model_dump_json()  # exact numbers for the supervisor


supervisor = create_agent(
    "anthropic:claude-haiku-5-5", tools=[check_stock],
    system_prompt="You are Lumen Books' assistant. Be brief.")

question = "Can I buy 5 copies of Dune for my book club?"
print(f"> {question}")
result = supervisor.invoke({"messages": [("user", question)]})
print(result["messages"][-1].text)
