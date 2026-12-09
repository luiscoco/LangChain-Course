# Prompt #104 - Limiting steps with recursion_limit
# Run prompt: "Wait until report 7 is ready, then tell me." (it never gets ready)

from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.errors import GraphRecursionError

checks = 0


@tool
def report_status(report_id: int) -> str:
    """Check if a report is ready. Check again until it is ready."""
    global checks
    checks += 1
    return f"Report {report_id} is still being generated. Check again."


agent = create_agent("anthropic:claude-haiku-5-5", tools=[report_status])

try:
    # Every model call and every tool step counts: 6 steps = about 3 rounds.
    result = agent.invoke({"messages": [("user", "Wait until report 7 is "
                                                 "ready, then tell me.")]},
                          config={"recursion_limit": 6})
    print(f"The model gave up by itself after {checks} checks:")
    print(result["messages"][-1].text)
except GraphRecursionError:
    print(f"Stopped by recursion_limit after {checks} status checks.")
