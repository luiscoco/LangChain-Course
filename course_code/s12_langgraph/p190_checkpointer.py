# Prompt #190 - A checkpointer in a graph
# Run prompts: Ana says what she loves, then Ana and Ben ask about it.

from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

model = init_chat_model("anthropic:claude-haiku-5-5")


def chatbot(state: MessagesState) -> dict:
    return {"messages": [model.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node(chatbot)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)
graph = builder.compile(checkpointer=InMemorySaver())  # saves every step


def chat(thread: str, text: str) -> None:
    config = {"configurable": {"thread_id": thread}}  # one thread per chat
    result = graph.invoke({"messages": [("user", text)]}, config)
    print(f"[{thread}] {text}\n  {result['messages'][-1].text}")


chat("ana", "Hi, I'm Ana. I love poetry.")
chat("ana", "What do I love?")
chat("ben", "What do I love?")
