# Prompt #111 - ToolRuntime in a tool
# Run prompt: "Where are my orders?" (as user ana, then as user leo)

from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.tools import ToolRuntime, tool

ORDERS = {"ana": ["#1042 Cosmos: shipped"],
          "leo": ["#1077 Sapiens: preparing", "#1081 Dune: shipped"]}


@dataclass
class UserContext:
    """Data from YOUR app, not from the model: who is logged in."""

    user_id: str


@tool
def my_orders(runtime: ToolRuntime[UserContext]) -> str:
    """List the orders of the current user."""
    # The model cannot see or change runtime: it is not in the tool schema.
    return "; ".join(ORDERS.get(runtime.context.user_id, [])) or "No orders."


print("schema the model sees:", my_orders.args)  # empty: no parameters

agent = create_agent("anthropic:claude-haiku-5-5", tools=[my_orders],
                     context_schema=UserContext)
for user in ["ana", "leo"]:
    result = agent.invoke({"messages": [("user", "Where are my orders?")]},
                          context=UserContext(user_id=user))
    print(f"{user}: {result['messages'][-1].text}")
