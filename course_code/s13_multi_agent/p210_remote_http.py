# Prompt #210 - Remote MCP servers over HTTP
# Run prompt: "In langchain-ai/langgraph, what does a checkpointer do?"
# DeepWiki is a free public MCP server about GitHub repositories.

import asyncio

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({
    "deepwiki": {"transport": "streamable_http",  # a server on the internet
                 "url": "https://mcp.deepwiki.com/mcp"},
    # Private servers need a key:  "headers": {"Authorization": "Bearer ..."}
})


async def main() -> None:
    tools = await client.get_tools()
    print("tools:", [tool.name for tool in tools])
    agent = create_agent(
        "anthropic:claude-haiku-5-5", tools=tools,
        system_prompt="Answer questions about GitHub repositories with the "
                      "DeepWiki tools. Answer in 2-3 sentences.")
    question = "In langchain-ai/langgraph, what does a checkpointer do?"
    result = await agent.ainvoke({"messages": [("user", question)]})
    print(result["messages"][-1].text)


asyncio.run(main())
