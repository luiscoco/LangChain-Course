# Prompt #169 - Two-step vs agentic RAG
# Run prompts: "Hi! Thanks for your help." and "What time do you open on Sunday?"

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool

from shop import build_store, format_docs

retriever = build_store().as_retriever(search_kwargs={"k": 3})
searches = []


@tool
def search_shop_docs(query: str) -> str:
    """Search the Lumen Books pages and staff handbook."""
    searches.append(query)
    return format_docs(retriever.invoke(query))


model = init_chat_model("anthropic:claude-haiku-5-5")
agent = create_agent(model, tools=[search_shop_docs],
                     system_prompt="You help Lumen Books customers.")


def two_step(question: str) -> str:
    """Always search, then answer: 1 search + 1 model call."""
    searches.append(question)
    context = format_docs(retriever.invoke(question))
    return model.invoke(f"Context:\n{context}\n\nQuestion: {question}").text


for question in ["Hi! Thanks for your help.", "What time do you open on Sunday?"]:
    for name, run in [("two-step", two_step), ("agentic", lambda q: agent.invoke(
            {"messages": [("user", q)]})["messages"][-1].text)]:
        searches.clear()
        answer = run(question)
        print(f"[{name}] {question} -> {len(searches)} search(es)\n  {answer}")
