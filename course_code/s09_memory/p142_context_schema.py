# Prompt #142 - context_schema
# Run prompt: "What does my plan include?" (as Ana and as Leo)

from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from langchain.tools import ToolRuntime, tool

LIMITS = {"free": "3 orders a month", "pro": "unlimited orders, free delivery"}


@dataclass
class AppContext:
    """Data from YOUR app for one run: not chosen by the model, not saved."""
    user_id: str
    language: str = "English"
    plan: str = "free"


@tool
def my_plan(runtime: ToolRuntime[AppContext]) -> str:
    """Get the current user's plan and what it includes."""
    plan = runtime.context.plan
    return f"{runtime.context.user_id} has the {plan} plan: {LIMITS[plan]}."


@dynamic_prompt
def their_language(request: ModelRequest) -> str:
    language = request.runtime.context.language
    return f"You are a bookshop support agent. Always answer in {language}."


agent = create_agent("anthropic:claude-haiku-5-5", tools=[my_plan],
                     middleware=[their_language], context_schema=AppContext)

for user in [AppContext("ana", language="Spanish", plan="pro"),
             AppContext("leo")]:
    result = agent.invoke(
        {"messages": [("user", "What does my plan include?")]}, context=user)
    print(f"{user.user_id}: {result['messages'][-1].text}")
print("keys in the state:", list(result))  # the context is not there
