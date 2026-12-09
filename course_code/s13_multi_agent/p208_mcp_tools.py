# Prompt #208 - MCP servers, clients and tools
# Start an MCP server, list its tools, call one yourself,
# then let a real model pick the MCP tool.

import asyncio
import sys
from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient

SERVERS = Path(__file__).parent / "servers"

client = MultiServerMCPClient({
    "math": {"transport": "stdio",  # the client starts the server itself
             "command": sys.executable,  # this Python
             "args": [str(SERVERS / "math_server.py")]},
})


async def main() -> None:
    tools = await client.get_tools()  # MCP tools -> LangChain tools
    for tool in tools:
        print(f"{tool.name}{list(tool.args)}: {tool.description}")
    multiply = next(tool for tool in tools if tool.name == "multiply")
    blocks = await multiply.ainvoke({"a": 18.9, "b": 2})  # content blocks
    print("multiply(18.9, 2) ->", blocks[0]["text"])

    # MCP tools are normal LangChain tools, so a model can ask for them:
    model = init_chat_model("anthropic:claude-haiku-5-5").bind_tools(tools)
    reply = await model.ainvoke("Three books at 14.50 each: what is the total?")
    by_name = {tool.name: tool for tool in tools}
    for call in reply.tool_calls:
        blocks = await by_name[call["name"]].ainvoke(call["args"])
        print("model asks:", call["name"], call["args"], "->", blocks[0]["text"])


asyncio.run(main())  # MCP is async: one server, many clients, any language
