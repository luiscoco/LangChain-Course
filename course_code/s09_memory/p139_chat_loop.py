# Prompt #139 - A terminal chat loop with memory
# Chat in the terminal; type "quit" to stop. Run it again: the chat goes on.

from pathlib import Path

from langchain.agents import create_agent
from langgraph.checkpoint.sqlite import SqliteSaver

DB = Path(__file__).with_name("chats.db")

with SqliteSaver.from_conn_string(str(DB)) as saver:
    agent = create_agent(
        "anthropic:claude-haiku-5-5", tools=[], checkpointer=saver,
        system_prompt="You are a friendly bookshop assistant. Be brief.")
    config = {"configurable": {"thread_id": "terminal-chat"}}

    saved = len(agent.get_state(config).values.get("messages", []))
    print(f"Welcome back! {saved} messages saved." if saved else "New chat.")

    while True:
        text = input("you: ").strip()
        if text.lower() in {"quit", "exit"}:
            break
        if text:
            result = agent.invoke({"messages": [("user", text)]}, config)
            print("bot:", result["messages"][-1].text)
