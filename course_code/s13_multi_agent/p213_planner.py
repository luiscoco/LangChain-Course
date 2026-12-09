# Prompt #213 - Project, step 1: the planner agent
# Splits a research question into focused sub-questions. No answers yet.

from langchain.agents import create_agent
from pydantic import BaseModel, Field

QUESTION = "Should a small bookshop in Spain start selling e-books in 2027?"


class Plan(BaseModel):
    sub_questions: list[str] = Field(
        description="2 to 4 focused questions that together answer the main "
                    "question. Each one must make sense on its own.")


planner = create_agent(
    "anthropic:claude-haiku-5-5", response_format=Plan,
    system_prompt="You plan research for a team. Split the question into "
                  "sub-questions a web search can answer. Don't answer.")


def plan(question: str) -> list[str]:
    result = planner.invoke({"messages": [("user", question)]})
    return result["structured_response"].sub_questions


if __name__ == "__main__":
    for sub_question in plan(QUESTION):
        print("-", sub_question)
