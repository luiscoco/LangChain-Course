# Prompt #147 - Remember and recall tools
# Run prompts: "I'm vegetarian and I hate coriander." and then, in a NEW
#              conversation, "Suggest a dinner for tonight."

from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.tools import ToolRuntime, tool
from langgraph.store.memory import InMemoryStore


@dataclass
class User:
    user_id: str


@tool
def remember(topic: str, fact: str, runtime: ToolRuntime[User]) -> str:
    """Save a lasting fact about the user under a short topic, like "diet"."""
    namespace = ("memories", runtime.context.user_id)  # one folder per user
    runtime.store.put(namespace, topic, {"text": fact})
    return f"Saved: {fact}"


@tool
def recall(runtime: ToolRuntime[User]) -> str:
    """Get every saved fact about the user. Call it before giving advice."""
    items = runtime.store.search(("memories", runtime.context.user_id))
    return "\n".join(f"{i.key}: {i.value['text']}" for i in items) or "Nothing."


SYSTEM = """You are a cooking assistant. Save lasting facts about the user
(diet, allergies, dislikes) with remember. Call recall before advice."""

if __name__ == "__main__":
    store = InMemoryStore()
    agent = create_agent("anthropic:claude-haiku-5-5", tools=[remember, recall],
                         system_prompt=SYSTEM, context_schema=User, store=store)
    ana = User("ana")

    agent.invoke({"messages": [
        ("user", "I'm vegetarian and I hate coriander.")]}, context=ana)
    print("in the store:", [i.value["text"] for i in store.search(("memories",))])

    # A new conversation: no history at all, only the store.
    result = agent.invoke({"messages": [
        ("user", "Suggest a dinner for tonight.")]}, context=ana)
    print(result["messages"][-1].text)
