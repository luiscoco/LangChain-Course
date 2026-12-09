# Prompt #138 - SqliteSaver
# Run prompt: "Hi, I'm Ana. Have we talked before?" (run the file twice)

from pathlib import Path

from langchain.agents import create_agent
from langgraph.checkpoint.sqlite import SqliteSaver

DB = Path(__file__).with_name("chats.db")  # a normal file: delete it to forget

with SqliteSaver.from_conn_string(str(DB)) as saver:  # opens and closes the DB
    agent = create_agent("anthropic:claude-haiku-5-5", tools=[],
                         checkpointer=saver)
    config = {"configurable": {"thread_id": "user-ana"}}

    saved = agent.get_state(config).values.get("messages", [])
    print(f"messages saved in {DB.name}: {len(saved)}")

    result = agent.invoke({"messages": [
        ("user", "Hi, I'm Ana. Have we talked before?")]}, config)
    print(result["messages"][-1].text)
