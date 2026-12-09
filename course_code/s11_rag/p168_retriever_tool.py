# Prompt #168 - A retriever as an agent tool
# Run prompt: "How much is shipping to Portugal, and can I return a book by post?"

from langchain.agents import create_agent
from langchain.tools import tool

from shop import build_store, format_docs

retriever = build_store().as_retriever(search_kwargs={"k": 3})


@tool
def search_shop_docs(query: str) -> str:
    """Search the Lumen Books pages and staff handbook. Use short queries
    about ONE topic; call it again for other topics."""
    return format_docs(retriever.invoke(query))


agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[search_shop_docs],
    system_prompt="You help Lumen Books customers. Search the shop documents "
                  "before answering. If they don't say, tell the user.",
)

question = ("How much is shipping to Portugal, "
            "and can I return a book by post?")
result = agent.invoke({"messages": [("user", question)]})
for message in result["messages"]:
    for call in getattr(message, "tool_calls", []):
        print("search:", call["args"]["query"])
print(result["messages"][-1].text)
