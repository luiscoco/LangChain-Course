# Prompt #192 - interrupt()
# The graph drafts a reply, then PAUSES until a person looks at it.

from typing import TypedDict

from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

model = init_chat_model("anthropic:claude-haiku-5-5")


class State(TypedDict):
    question: str
    draft: str
    decision: str


def draft(state: State) -> dict:
    prompt = f"Reply in 2 sentences to this customer:\n{state['question']}"
    return {"draft": model.invoke(prompt).text}


def review(state: State) -> dict:
    decision = interrupt({"draft": state["draft"]})  # pause here
    return {"decision": decision}  # runs only after a resume


builder = StateGraph(State)
builder.add_node(draft)
builder.add_node(review)
builder.add_edge(START, "draft")
builder.add_edge("draft", "review")
builder.add_edge("review", END)
graph = builder.compile(checkpointer=InMemorySaver())  # needed to pause

config = {"configurable": {"thread_id": "ticket-7"}}
result = graph.invoke({"question": "Can I return a book I got as a gift?"},
                      config)
print("paused with:", result["__interrupt__"][0].value)
print("next node:", graph.get_state(config).next)
