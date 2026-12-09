"""A tiny MCP server that tells the time in a few cities (Lecture 103)."""
from datetime import datetime, timedelta, timezone

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Clock", log_level="WARNING")
UTC_OFFSETS = {"madrid": 1, "lisbon": 0, "new york": -5, "tokyo": 9}  # winter


@mcp.tool()
def current_time(city: str) -> str:
    """The current local time in a city: Madrid, Lisbon, New York or Tokyo."""
    offset = UTC_OFFSETS.get(city.strip().lower())
    if offset is None:
        return f"Unknown city: {city}"
    now = datetime.now(timezone.utc) + timedelta(hours=offset)
    return now.strftime("%A %H:%M")


if __name__ == "__main__":
    mcp.run(transport="stdio")
