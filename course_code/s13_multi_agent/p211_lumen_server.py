# Prompt #211 - A FastMCP server with one tool
# An MCP client starts this file (Prompt #212). To try it by hand, open
# the MCP Inspector (needs Node.js):
#   npx @modelcontextprotocol/inspector python p211_lumen_server.py

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Lumen Books", log_level="WARNING")  # the name clients see
STOCK = {"dune": ("Dune", 3, 18.90), "emma": ("Emma", 0, 9.50),
         "kindred": ("Kindred", 5, 14.00)}


@mcp.tool()  # the name, docstring and type hints become the tool schema
def check_stock(title: str) -> str:
    """Check whether Lumen Books has a book in stock, and its price."""
    book = STOCK.get(title.strip().lower())
    if book is None:
        return f"'{title}' is not in our catalogue."
    name, copies, price = book
    return f"{name}: {copies} in stock, {price:.2f} EUR"


if __name__ == "__main__":
    mcp.run()  # stdio: reads requests from stdin, answers on stdout
    # mcp.run(transport="streamable-http")  # or: http://127.0.0.1:8000/mcp
