# Prompt #137 - Separate threads for separate users
# Run prompts: Ana and Leo introduce themselves, then both ask "What do I like?"

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent("anthropic:claude-haiku-5-5", tools=[],
                     checkpointer=InMemorySaver())


def ask(thread_id: str, question: str) -> None:
    config = {"configurable": {"thread_id": thread_id}}
    result = agent.invoke({"messages": [("user", question)]}, config)
    print(f"[{thread_id}] > {question}\n  {result['messages'][-1].text}")


# In a real app the thread id comes from YOUR login, never from the user.
ask("user-ana", "Hi, I'm Ana. I love sci-fi.")
ask("user-leo", "Hi, I'm Leo. I love history books.")
ask("user-ana", "What is my name, and what do I like?")
ask("user-leo", "What is my name, and what do I like?")
