# Prompt #97 - A toolkit: tools that share a connection
# Run prompt: "Which products are out of stock, and what is our cheapest product?"

import sqlite3

from langchain.chat_models import init_chat_model
from langchain.tools import tool


class ShopDatabaseToolkit:
    """Several tools that use the same database connection."""

    def __init__(self, connection: sqlite3.Connection):
        self.db = connection

    def get_tools(self):
        db = self.db

        @tool
        def list_tables() -> str:
            """List the tables in the shop database."""
            rows = db.execute("SELECT name FROM sqlite_master WHERE type='table'")
            return ", ".join(row[0] for row in rows)

        @tool
        def describe_table(table: str) -> str:
            """Show the columns of one table. Call it before writing SQL."""
            rows = db.execute(f"PRAGMA table_info({table})").fetchall()
            return ", ".join(f"{row[1]} {row[2]}" for row in rows) or "no table"

        @tool
        def run_select(sql: str) -> str:
            """Run one read-only SELECT query and return the rows."""
            if not sql.strip().upper().startswith("SELECT"):
                return "Error: only SELECT queries are allowed."
            return str(db.execute(sql).fetchall())

        return [list_tables, describe_table, run_select]


db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE products (name TEXT, price REAL, stock INTEGER)")
db.executemany("INSERT INTO products VALUES (?, ?, ?)",
               [("Blue mug", 9.5, 14), ("White mug", 9.5, 0),
                ("T-shirt", 19.0, 31), ("Sticker", 2.0, 0)])

tools = {t.name: t for t in ShopDatabaseToolkit(db).get_tools()}
model = init_chat_model("anthropic:claude-haiku-5-5")
model = model.bind_tools(list(tools.values()))

messages = [("human", "Which products are out of stock, "
                      "and what is our cheapest product?")]
while True:
    ai_message = model.invoke(messages)
    messages.append(ai_message)
    if not ai_message.tool_calls:
        break
    for call in ai_message.tool_calls:
        print(f"  {call['name']}({call['args']})")
        messages.append(tools[call["name"]].invoke(call))

print(ai_message.text)
