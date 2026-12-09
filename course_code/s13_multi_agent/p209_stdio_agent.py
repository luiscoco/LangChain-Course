# Prompt #209 - MultiServerMCPClient over stdio
# Run prompt: "What time is it in Tokyo? And how much are 3 books
#              at 18.90 EUR?"

import asyncio
import sys
from pathlib import Path

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

SERVERS = Path(__file__).parent / "servers"


def local(script: str) -> dict:
    """A server that runs on this computer, started by the client."""
    return {"transport": "stdio", "command": sys.executable,
            "args": [str(SERVERS / script)]}


client = MultiServerMCPClient({"math": local("math_server.py"),
                               "clock": local("clock_server.py")})


async def main() -> None:
    tools = await client.get_tools()  # the tools of BOTH servers
    print("tools:", [tool.name for tool in tools])
    agent = create_agent("anthropic:claude-haiku-5-5", tools=tools)
    question = ("What time is it in Tokyo? "
                "And how much are 3 books at 18.90 EUR?")
    result = await agent.ainvoke({"messages": [("user", question)]})
    for message in result["messages"]:
        for call in getattr(message, "tool_calls", []):
            print(f"  {call['name']}({call['args']})")
    print(result["messages"][-1].text)


asyncio.run(main())
