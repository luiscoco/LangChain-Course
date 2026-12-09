# Prompt #179 - Project: chatting with citations
# Chat in the terminal; type "quit" to stop. Run p178 first to build the index.

from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

from p178_index_folder import open_index, update_index
from shop import format_docs

store = open_index()
update_index(store)  # cheap when nothing changed
retriever = store.as_retriever(search_kwargs={"k": 4})


@tool
def search_docs(query: str) -> str:
    """Search the shop's documents. Write a complete query: the search does
    not see the conversation. Call it once per topic."""
    return format_docs(retriever.invoke(query))


SYSTEM = """You answer questions about Lumen Books from its documents.
Always search first. After each fact, cite its source in brackets, like
[shipping.txt] or [handbook.pdf, page 2]. If the documents don't say,
answer "I couldn't find that in our documents." Be brief."""

agent = create_agent("anthropic:claude-haiku-5-5", tools=[search_docs],
                     system_prompt=SYSTEM, checkpointer=InMemorySaver())

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "terminal"}}
    while (question := input("you: ").strip()).lower() not in {"quit", "exit"}:
        result = agent.invoke({"messages": [("user", question)]}, config)
        print("bot:", result["messages"][-1].text)
