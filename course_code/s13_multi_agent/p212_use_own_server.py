# Prompt #212 - Using your server from an agent
# Run prompt: "Do you have Dune and Emma?"

import asyncio
import sys
from pathlib import Path

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

SERVER = Path(__file__).parent / "p211_lumen_server.py"

client = MultiServerMCPClient({
    "lumen": {"transport": "stdio", "command": sys.executable,
              "args": [str(SERVER)]},
})


async def main() -> None:
    tools = await client.get_tools()
    agent = create_agent("anthropic:claude-haiku-5-5", tools=tools,
                         system_prompt="You are Lumen Books' assistant.")
    question = "Do you have Dune and Emma?"
    result = await agent.ainvoke({"messages": [("user", question)]})
    for message in result["messages"]:
        if message.type == "tool":
            print(f"  {message.name} -> {message.text}")
    print(result["messages"][-1].text)


asyncio.run(main())
