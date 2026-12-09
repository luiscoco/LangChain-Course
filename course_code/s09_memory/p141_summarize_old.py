# Prompt #141 - Summarizing old messages
# Run prompts: 5 turns in one thread; the saved history stays short

from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[],
    checkpointer=InMemorySaver(),
    middleware=[SummarizationMiddleware(
        model="anthropic:claude-haiku-5-5",
        trigger=("messages", 6),   # summarize when the thread reaches 6
        keep=("messages", 2),      # keep the last 2 as they are
    )],
)
config = {"configurable": {"thread_id": "gift-chat"}}

for question in ["Hi, I'm Ana.", "I need a gift for my dad.",
                 "He loves history, especially Rome.", "He reads on a Kindle.",
                 "What is my name, and what gift fits?"]:
    result = agent.invoke({"messages": [("user", question)]}, config)
    saved = agent.get_state(config).values["messages"]
    print(f"[{len(saved)} saved] {result['messages'][-1].text}")
