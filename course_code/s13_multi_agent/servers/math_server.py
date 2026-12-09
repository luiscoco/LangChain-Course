"""A tiny MCP server with two math tools (Lectures 102 and 103).

An MCP client starts it and talks to it through stdin and stdout.
"""
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Math", log_level="WARNING")


@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b


@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


if __name__ == "__main__":
    mcp.run(transport="stdio")
