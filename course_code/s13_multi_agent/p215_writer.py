# Prompt #215 - Project, step 3: the writer agent
# Turns the findings into a short report. It never searches by itself.

from langchain.agents import create_agent

from p214_searcher import Findings

writer = create_agent(
    "anthropic:claude-haiku-5-5",
    system_prompt="You write short research reports in Markdown: a title, "
                  "a 2-sentence answer, one short section per sub-question "
                  "and a numbered Sources list. Use ONLY the findings you are "
                  "given, and cite them like [1].")


def write_report(question: str, findings: list[Findings]) -> str:
    blocks = [f"Sub-question: {f.question}\n"
              + "\n".join(f"- {note}" for note in f.notes)
              + "\nSources: " + ", ".join(f.sources) for f in findings]
    prompt = f"Question: {question}\n\nFindings:\n\n" + "\n\n".join(blocks)
    result = writer.invoke({"messages": [("user", prompt)]})
    return result["messages"][-1].text


if __name__ == "__main__":
    sample = Findings(question="How fast are e-book sales growing in Spain?",
                      notes=["(a sample fact for testing the writer)"],
                      sources=["https://example.com/report"])
    print(write_report("Should we sell e-books?", [sample]))
