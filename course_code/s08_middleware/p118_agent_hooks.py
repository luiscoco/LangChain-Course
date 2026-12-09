# Prompt #118 - The agent hooks: before and after the model
# Run prompt: "What is 6 x 7?"

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain.tools import tool


@tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


class ShowHooks(AgentMiddleware):
    """A middleware that only prints when each hook runs."""

    def before_agent(self, state, runtime):
        print("before_agent  (once, at the start)")

    def before_model(self, state, runtime):
        print(f"before_model  ({len(state['messages'])} messages so far)")

    def after_model(self, state, runtime):
        last = state["messages"][-1]
        print(f"after_model   (tool calls: {len(last.tool_calls)})")

    def after_agent(self, state, runtime):
        print("after_agent   (once, at the end)")


agent = create_agent("anthropic:claude-haiku-5-5", tools=[multiply],
                     middleware=[ShowHooks()])
result = agent.invoke({"messages": [("user", "What is 6 x 7?")]})
print("answer:", result["messages"][-1].text)
