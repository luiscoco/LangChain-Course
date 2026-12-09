# Prompt #182 - State, nodes and edges
# One node in plain Python, one with a model, joined by edges.

from typing import TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph

model = init_chat_model("anthropic:claude-haiku-5-5")


class State(TypedDict):  # the data every node can read
    text: str
    words: int
    summary: str


def count_words(state: State) -> dict:  # a node: reads the state...
    return {"words": len(state["text"].split())}  # ...returns an update


def summarize(state: State) -> dict:
    prompt = f"Summarize in one short sentence:\n{state['text']}"
    return {"summary": model.invoke(prompt).text}


builder = StateGraph(State)
builder.add_node("count_words", count_words)
builder.add_node("summarize", summarize)
builder.add_edge(START, "count_words")  # edges: the order of the steps
builder.add_edge("count_words", "summarize")
builder.add_edge("summarize", END)
graph = builder.compile()

text = ("Lumen Books opens a second shop in Valencia in March. It will have a "
        "café, a children's corner and weekly readings by local authors.")
result = graph.invoke({"text": text})  # the first state
print(result["words"], "words")
print(result["summary"])
