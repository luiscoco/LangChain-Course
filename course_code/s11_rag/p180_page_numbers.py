# Prompt #180 - Project: answers with page numbers
# Run prompts: "Who must approve a refund of 80 euros?" and "Do you sell DVDs?"

from langchain.agents import create_agent
from pydantic import BaseModel, Field

from p179_chat_citations import SYSTEM, search_docs


class Source(BaseModel):
    file: str = Field(description="The file name, e.g. handbook.pdf")
    page: int | None = Field(default=None, description="The page, for PDFs")


class Answer(BaseModel):
    text: str = Field(description="The answer, without the sources.")
    found: bool = Field(description="True only if the documents answer it.")
    sources: list[Source] = Field(description="Only sources that support the "
                                              "answer. Empty if they don't.")


agent = create_agent("anthropic:claude-haiku-5-5", tools=[search_docs],
                     system_prompt=SYSTEM, response_format=Answer)

for question in ["Who must approve a refund of 80 euros?", "Do you sell DVDs?"]:
    answer = agent.invoke({"messages": [("user", question)]})[
        "structured_response"]
    print(f"> {question}\n  {answer.text}")
    if not answer.found:  # a clear signal for the app: no sources to show
        print("  (not in the documents)")
        continue
    for source in answer.sources:
        page = f", page {source.page}" if source.page else ""
        print(f"  source: {source.file}{page}")
