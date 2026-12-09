# Prompt #188 - ToolNode and tools_condition
# Run prompt: "Where is order 1042, and when do you open on Sunday?"

from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition


@tool
def order_status(order_id: str) -> str:
    """Get the status of a Lumen Books order."""
    orders = {"1042": "shipped on 2 December, arrives on Friday"}
    return orders.get(order_id, "order not found")


@tool
def opening_hours(day: str) -> str:
    """Get the shop's opening hours for a day of the week."""
    return "10:00 to 14:00" if day.lower() == "sunday" else "9:30 to 20:30"


tools = [order_status, opening_hours]
model = init_chat_model("anthropic:claude-haiku-5-5").bind_tools(tools)


def agent(state: MessagesState) -> dict:
    return {"messages": [model.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node(agent)
builder.add_node("tools", ToolNode(tools))  # runs the tool calls
builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)  # tools, or END
builder.add_edge("tools", "agent")  # the loop
graph = builder.compile()

QUESTION = "Where is order 1042, and when do you open on Sunday?"

if __name__ == "__main__":
    result = graph.invoke({"messages": [("user", QUESTION)]})
    for message in result["messages"]:
        calls = [f"{c['name']}({c['args']})"
                 for c in getattr(message, "tool_calls", [])]
        print(f"{message.type:5} {message.text or ', '.join(calls)}")
