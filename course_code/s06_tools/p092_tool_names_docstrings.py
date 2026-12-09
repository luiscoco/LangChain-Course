# Prompt #92 - Names and docstrings that guide the model
# Run prompt: "Where is my order 1042?" (vague tools, then clear tools)

from langchain.chat_models import init_chat_model
from langchain.tools import tool


# Vague: the model must guess which one to use.
@tool
def lookup_a(query: str) -> str:
    """Looks things up."""
    return "..."


@tool
def lookup_b(query: str) -> str:
    """Looks things up."""
    return "..."


# Clear: the name says what it does; the docstring says WHEN to use it.
@tool
def find_order(order_id: str) -> str:
    """Get the status and delivery date of a customer's order.

    Use it when the user asks where an order is or when it will arrive.
    """
    return "..."


@tool
def search_products(keywords: str) -> str:
    """Search the product catalogue by keywords. Use it for questions
    about products, prices or availability, never for orders."""
    return "..."


model = init_chat_model("anthropic:claude-haiku-5-5")
question = "Where is my order 1042?"
for tools in [[lookup_a, lookup_b], [find_order, search_products]]:
    response = model.bind_tools(tools).invoke(question)
    calls = [f"{c['name']}({c['args']})" for c in response.tool_calls]
    print(" / ".join(t.name for t in tools), "->", calls or response.text[:60])
