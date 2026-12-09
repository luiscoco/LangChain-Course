# Prompt #129 - Retry middleware for models and tools
# Run prompt: "What is today's EUR to USD rate?" (the rate API fails twice)

from langchain.agents import create_agent
from langchain.agents.middleware import ModelRetryMiddleware, ToolRetryMiddleware
from langchain.tools import tool

attempts = 0


@tool
def get_rate(base: str, target: str) -> str:
    """Get today's exchange rate between two currencies."""
    global attempts
    attempts += 1
    if attempts < 3:  # pretend the API is down twice
        print(f"  get_rate attempt {attempts}: ConnectionError")
        raise ConnectionError("rate service unavailable")
    print(f"  get_rate attempt {attempts}: OK")
    return f"1 {base} = 1.0827 {target}"


agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[get_rate],
    middleware=[
        ModelRetryMiddleware(max_retries=2),  # model errors: overloaded, timeouts
        ToolRetryMiddleware(max_retries=3, tools=["get_rate"],
                            initial_delay=0.5),  # waits 0.5 s, 1 s, 2 s...
    ],
)

question = "What is today's EUR to USD rate?"
result = agent.invoke({"messages": [("user", question)]})
print(result["messages"][-1].text)
