# Prompt #125 - ToolCallLimitMiddleware
# Run prompt: "Find the cheapest flight from Madrid to Paris, Rome, Berlin
#              or Oslo."

from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware
from langchain.tools import tool

PRICES = {"Paris": 89, "Rome": 64, "Berlin": 102, "Oslo": 140}


@tool
def search_flights(destination: str) -> str:
    """Search flights from Madrid to one city. Each search costs us money."""
    return f"Madrid -> {destination}: from {PRICES.get(destination, '?')} EUR"


agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[search_flights],
    # At most 2 searches per run; after that, the model is told to stop.
    middleware=[ToolCallLimitMiddleware(tool_name="search_flights", run_limit=2)],
)

result = agent.invoke({"messages": [("user", "Find the cheapest flight from "
                                     "Madrid to Paris, Rome, Berlin or Oslo.")]})
for message in result["messages"]:
    if message.type == "tool":
        print("tool:", message.content)
print(result["messages"][-1].text)
