# Prompt #202 - One agent or several: a decision checklist
# Run prompts: two project ideas, checked against the same four questions.

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field


class Checklist(BaseModel):
    """Answer each question about the project honestly."""
    many_tools: bool = Field(description="Does it need more than ~10 tools?")
    separate_areas: bool = Field(
        description="Does it cover separate areas, each with its own rules?")
    parallel_work: bool = Field(
        description="Can parts of the work run at the same time?")
    different_access: bool = Field(
        description="Do some parts need data or tools others must not have?")
    reason: str = Field(description="One sentence that explains the answers.")


model = init_chat_model("anthropic:claude-haiku-5-5")
checker = model.with_structured_output(Checklist)

for idea in ["A bot that answers questions about opening hours and shipping.",
             "An assistant for orders, returns, the catalogue, author events "
             "and staff rotas."]:
    checklist = checker.invoke(f"Project: {idea}")
    yes = sum([checklist.many_tools, checklist.separate_areas,
               checklist.parallel_work, checklist.different_access])
    verdict = "several agents" if yes >= 2 else "one agent"
    print(f"> {idea}\n  {yes}/4 yes -> {verdict}. {checklist.reason}")
