# Prompt #108 - ToolStrategy and ProviderStrategy
# Run prompt: "Rate the movie Up in one word and a score." (once per strategy)

from langchain.agents import create_agent
from langchain.agents.structured_output import ProviderStrategy, ToolStrategy
from pydantic import BaseModel, Field


class Rating(BaseModel):
    word: str = Field(description="One word")
    score: int = Field(ge=1, le=10)


question = {"messages": [("user", "Rate the movie Up in one word and a score.")]}

for strategy in [ToolStrategy(Rating), ProviderStrategy(Rating)]:
    agent = create_agent("anthropic:claude-haiku-5-5", tools=[],
                         response_format=strategy)
    result = agent.invoke(question)
    kinds = [type(m).__name__.removesuffix("Message") for m in result["messages"]]
    print(f"{type(strategy).__name__:<17}{result['structured_response']}")
    print(f"{'':<17}messages: {' > '.join(kinds)}")
