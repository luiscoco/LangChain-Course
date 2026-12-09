# Prompt #124 - ModelCallLimitMiddleware
# Run prompt: "Wait until report 7 is ready, then tell me." (it never gets ready)

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langchain.tools import tool


@tool
def report_status(report_id: int) -> str:
    """Check if a report is ready. Check again until it is ready."""
    return f"Report {report_id} is still being generated. Check again."


agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[report_status],
    # At most 3 model calls per run. "end" stops politely instead of raising.
    middleware=[ModelCallLimitMiddleware(run_limit=3, exit_behavior="end")],
)

result = agent.invoke({"messages": [
    ("user", "Wait until report 7 is ready, then tell me.")]})
print("messages:", " > ".join(m.type for m in result["messages"]))
print("last message:", result["messages"][-1].text)
