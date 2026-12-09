# Prompt #193 - Resuming with Command(resume=...)
# Type "ok" to send the draft, or type your own reply instead.

from typing import TypedDict

from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

model = init_chat_model("anthropic:claude-haiku-5-5")


class State(TypedDict):
    question: str
    draft: str
    reply: str


def draft(state: State) -> dict:
    prompt = f"Reply in 2 sentences to this customer:\n{state['question']}"
    return {"draft": model.invoke(prompt).text}


def review(state: State) -> dict:
    # On resume this node runs AGAIN, and interrupt() returns the answer.
    answer = interrupt({"draft": state["draft"]})
    return {"reply": state["draft"] if answer == "ok" else answer}


def send(state: State) -> dict:
    print(f"  SENT: {state['reply']}")
    return {}


builder = StateGraph(State)
for node in [draft, review, send]:
    builder.add_node(node)
builder.add_edge(START, "draft")
builder.add_edge("draft", "review")
builder.add_edge("review", "send")
builder.add_edge("send", END)
graph = builder.compile(checkpointer=InMemorySaver())

for ticket, question in [("t-7", "Can I return a book I got as a gift?"),
                         ("t-8", "Do you deliver to Andorra?")]:
    config = {"configurable": {"thread_id": ticket}}
    paused = graph.invoke({"question": question}, config)
    print(f"[{ticket}] {question}\n  draft: "
          f"{paused['__interrupt__'][0].value['draft']}")
    answer = input("  ok, or your own reply: ")
    graph.invoke(Command(resume=answer), config)  # continue from the pause
