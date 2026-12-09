# Prompt #112 - Updating state with Command
# Run prompt: "Add Cosmos and Dune to my cart."

import operator
from typing import Annotated

from langchain.agents import AgentState, create_agent
from langchain.messages import ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.types import Command


class ShopState(AgentState):
    # operator.add JOINS the lists, so two tool calls in one step both count.
    cart: Annotated[list[str], operator.add]


@tool
def add_to_cart(title: str, runtime: ToolRuntime) -> Command:
    """Add one book to the shopping cart."""
    return Command(update={
        "cart": [title],  # added to the state, not only to the conversation
        "messages": [ToolMessage(f"Added {title}.",
                                 tool_call_id=runtime.tool_call_id)],
    })


@tool
def show_cart(runtime: ToolRuntime) -> str:
    """Show the books in the cart."""
    return ", ".join(runtime.state["cart"]) or "The cart is empty."


agent = create_agent("anthropic:claude-haiku-5-5",
                     tools=[add_to_cart, show_cart], state_schema=ShopState)

result = agent.invoke({"messages": [("user", "Add Cosmos and Dune to my cart.")],
                       "cart": []})
print("cart in state:", result["cart"])
print(result["messages"][-1].text)
