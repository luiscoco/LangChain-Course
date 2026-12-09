# Prompt #148 - Short-term memory, long-term memory and context compared
# Run prompts: two messages in chat-1, then one question in a new chat-2

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from p147_memory_tools import User, recall, remember

SYSTEM = """You are a helpful assistant. Use remember ONLY for lasting,
important facts (health, diet). Call recall before giving advice."""

agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[remember, recall],
    system_prompt=SYSTEM,
    context_schema=User,           # context: who is asking, for each run
    checkpointer=InMemorySaver(),  # short-term: the messages of one thread
    store=InMemoryStore(),         # long-term: facts for every thread
)
ana = User("ana")


def ask(thread_id: str, question: str) -> None:
    config = {"configurable": {"thread_id": thread_id}}
    result = agent.invoke({"messages": [("user", question)]}, config,
                          context=ana)
    print(f"[{thread_id}] > {question}\n  {result['messages'][-1].text}")


ask("chat-1", "I'm allergic to nuts. Also, my cat is called Miso.")
ask("chat-1", "What is my cat called?")  # same thread: the history knows
ask("chat-2", "What is my cat called? And suggest a snack.")  # only the store
