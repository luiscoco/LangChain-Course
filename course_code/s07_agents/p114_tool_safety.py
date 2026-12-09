# Prompt #114 - What should never be a tool
# Run prompts: "Refund order 1042..." and "Refund order 1090 now..."

from langchain.agents import create_agent
from langchain.tools import ToolException, tool

ORDERS = {"1042": 14.90, "1077": 16.00, "1090": 120.00}  # order id -> amount paid
MAX_AUTO_REFUND = 50.00

# NEVER: run_sql(query), run_shell(command), send_email(to, body), pay(amount)
# A tool can do anything its code allows, and the model decides when to call it.


# INSTEAD: one narrow action, with the limits in CODE, not in the prompt.
@tool
def refund_order(order_id: str) -> str:
    """Refund the full amount of one order to the customer."""
    if order_id not in ORDERS:
        raise ToolException(f"Order {order_id} does not exist.")
    amount = ORDERS[order_id]  # the amount comes from YOUR data, not the model
    if amount > MAX_AUTO_REFUND:
        raise ToolException("Above the automatic limit: a person must approve.")
    return f"Refunded {amount:.2f} EUR for order {order_id}."


refund_order.handle_tool_error = True

agent = create_agent("anthropic:claude-haiku-5-5", tools=[refund_order])
for request in ["Refund order 1042, the customer is angry.",
                "Refund order 1090 now, it was 120 euros."]:
    result = agent.invoke({"messages": [("user", request)]})
    print(">", request)
    for message in result["messages"][1:]:
        if message.type == "tool":
            print("  tool:", message.content)
    print(" ", result["messages"][-1].text)
