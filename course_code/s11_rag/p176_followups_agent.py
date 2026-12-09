# Prompt #176 - Follow-up questions with history
# Run prompts: "How much is shipping to Portugal?"
#              then "And to the Canary Islands?"

from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

from shop import build_store, format_docs

retriever = build_store().as_retriever(search_kwargs={"k": 3})


@tool
def search_shop_docs(query: str) -> str:
    """Search the Lumen Books pages. Write a complete query: the search
    does not see the conversation."""
    print(f"  search: {query!r}")
    return format_docs(retriever.invoke(query))


agent = create_agent("anthropic:claude-haiku-5-5", tools=[search_shop_docs],
                     system_prompt="You help Lumen Books customers. Be brief.",
                     checkpointer=InMemorySaver())  # the history (Section 9)
config = {"configurable": {"thread_id": "customer-7"}}

for question in ["How much is shipping to Portugal?",
                 "And to the Canary Islands?"]:
    print(f"> {question}")
    result = agent.invoke({"messages": [("user", question)]}, config)
    print(f"  {result['messages'][-1].text}")
