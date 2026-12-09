# Prompt #122 - @wrap_tool_call
# Run prompt: "How many copies of Cosmos and of Dune do we have?"

import time

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_tool_call
from langchain.messages import ToolMessage
from langchain.tools import tool

STOCK = {"Cosmos": 4}


@tool
def check_stock(title: str) -> int:
    """Get the number of copies of one book in the shop."""
    return STOCK[title]  # a KeyError for unknown titles: a bug we did not catch


@wrap_tool_call
def safe_and_timed(request, handler):
    """Runs around EVERY tool call: time it, and turn crashes into messages."""
    call = request.tool_call
    start = time.perf_counter()
    try:
        result = handler(request)  # this runs the tool
    except Exception as error:
        result = ToolMessage(f"Tool failed: {error!r}",
                             tool_call_id=call["id"], status="error")
    ms = (time.perf_counter() - start) * 1000
    print(f"  {call['name']}({call['args']}) -> {result.content} [{ms:.1f} ms]")
    return result


agent = create_agent("anthropic:claude-haiku-5-5", tools=[check_stock],
                     middleware=[safe_and_timed])
result = agent.invoke({"messages": [
    ("user", "How many copies of Cosmos and of Dune do we have?")]})
print(result["messages"][-1].text)
