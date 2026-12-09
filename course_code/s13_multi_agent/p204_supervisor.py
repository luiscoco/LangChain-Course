# Prompt #204 - A supervisor that calls subagents
# Run prompt: "Do you have Dune in stock? And where is my order 1042?"

from langchain.agents import create_agent
from langchain.tools import tool

from shop_tools import order_status, search_books

catalogue_agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[search_books],
    system_prompt="You answer questions about Lumen Books' catalogue.")
orders_agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[order_status],
    system_prompt="You answer questions about Lumen Books orders.")


def ask(agent, request: str) -> str:
    result = agent.invoke({"messages": [("user", request)]})  # a fresh chat
    return result["messages"][-1].text  # only the final answer goes back


@tool
def ask_catalogue(request: str) -> str:
    """Ask the catalogue specialist about books, stock and prices.
    Write a complete request: the specialist can't see the conversation."""
    print(f"  -> catalogue: {request}")
    return ask(catalogue_agent, request)


@tool
def ask_orders(request: str) -> str:
    """Ask the orders specialist about the status of an order.
    Write a complete request, with the order number."""
    print(f"  -> orders: {request}")
    return ask(orders_agent, request)


supervisor = create_agent(
    "anthropic:claude-haiku-5-5", tools=[ask_catalogue, ask_orders],
    system_prompt="You are Lumen Books' assistant. Ask the specialists "
                  "for facts, then give the customer one short answer.")

question = "Do you have Dune in stock? And where is my order 1042?"
print(f"> {question}")
result = supervisor.invoke({"messages": [("user", question)]})
print(result["messages"][-1].text)
