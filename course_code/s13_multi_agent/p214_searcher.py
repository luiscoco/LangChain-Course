# Prompt #214 - Project, step 2: the search agent
# Answers ONE sub-question with web searches: facts and their URLs.

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_anthropic.middleware import AnthropicPauseTurnMiddleware
from pydantic import BaseModel, Field


class Findings(BaseModel):
    question: str
    notes: list[str] = Field(description="3 to 5 short facts, with numbers "
                                         "and years where possible.")
    sources: list[str] = Field(description="The URLs the facts come from.")


web_search = {"type": "web_search_20250305", "name": "web_search",
              "max_uses": 3}  # Claude's built-in search (Lecture 49)

# Step 1: an agent searches and writes notes, each with its URL.
searcher = create_agent(
    "anthropic:claude-haiku-5-5", tools=[web_search],
    # Long web-search turns can pause (stop_reason "pause_turn"): continue them.
    middleware=[AnthropicPauseTurnMiddleware()],
    system_prompt="Search the web and write 3 to 5 facts, each followed by "
                  "the full URL it comes from. No opinions, no advice.")

# Step 2: one plain call turns the notes into Findings.
to_findings = init_chat_model(
    "anthropic:claude-haiku-5-5").with_structured_output(Findings)


def research(question: str) -> Findings:
    result = searcher.invoke({"messages": [("user", question)]})
    notes = result["messages"][-1].text
    return to_findings.invoke(f"Question: {question}\n\nNotes:\n{notes}")


if __name__ == "__main__":
    findings = research("What share of book sales in Spain are e-books?")
    for note in findings.notes:
        print("-", note)
    print("sources:", findings.sources)
