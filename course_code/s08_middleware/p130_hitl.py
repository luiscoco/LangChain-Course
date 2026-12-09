# Prompt #130 - HumanInTheLoopMiddleware
# Run prompt: "Cancel order 1077, the customer changed their mind."

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command


@tool
def get_order(order_id: str) -> str:
    """Get the status of an order."""
    return f"Order {order_id}: Sapiens, 16.00 EUR, not shipped yet."


@tool
def cancel_order(order_id: str) -> str:
    """Cancel an order and refund the customer."""
    return f"Order {order_id} cancelled and refunded."


agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[get_order, cancel_order],
    # Pause before cancel_order. get_order is safe: it runs without asking.
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"cancel_order": True})],
    checkpointer=InMemorySaver(),  # a pause needs saved state (Section 9)
)
config = {"configurable": {"thread_id": "support-42"}}  # which run to resume

result = agent.invoke({"messages": [
    ("user", "Cancel order 1077, the customer changed their mind.")]}, config)

# The run PAUSED. It is waiting for a person:
request = result["__interrupt__"][0].value["action_requests"][0]
print("waiting for approval:", request["name"], request["args"])

# ...later, a person clicks "Approve" in your app:
approve = {"decisions": [{"type": "approve"}]}
result = agent.invoke(Command(resume=approve), config)
print(result["messages"][-1].text)
