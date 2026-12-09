# Prompt #120 - @dynamic_prompt
# Run prompt: "What is a vector store?" (for a beginner, then for an expert)

from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt


@dataclass
class UserContext:
    name: str
    level: str  # "beginner" or "expert"


@dynamic_prompt
def prompt_for_user(request: ModelRequest) -> str:
    """Build the system prompt for THIS call, from the run's context."""
    user = request.runtime.context
    if user.level == "beginner":
        style = "Explain it to a curious 12-year-old, with one daily example."
    else:
        style = "Be precise and technical. No analogies."
    return f"You are a tutor talking to {user.name}. {style} Max 2 sentences."


agent = create_agent("anthropic:claude-haiku-5-5", tools=[],
                     middleware=[prompt_for_user], context_schema=UserContext)

for user in [UserContext("Leo", "beginner"), UserContext("Ana", "expert")]:
    result = agent.invoke({"messages": [("user", "What is a vector store?")]},
                          context=user)
    print(f"{user.name} ({user.level}):\n  {result['messages'][-1].text}")
