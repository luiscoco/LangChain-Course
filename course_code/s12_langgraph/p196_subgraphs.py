# Prompt #196 - Subgraphs
# A "review" graph (spelling, then tone) used as ONE node of a bigger graph.

from typing import TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph

model = init_chat_model("anthropic:claude-haiku-5-5")


class State(TypedDict):  # both graphs share the key "text"
    request: str
    text: str


# The subgraph: a small graph of its own, built and compiled as usual.
def spelling(state: State) -> dict:
    return {"text": state["text"].replace("recieve", "receive")}


def tone(state: State) -> dict:
    return {"text": state["text"].replace("!!!", "!")}


review_builder = StateGraph(State)
review_builder.add_node(spelling)
review_builder.add_node(tone)
review_builder.add_edge(START, "spelling")
review_builder.add_edge("spelling", "tone")
review_builder.add_edge("tone", END)
review = review_builder.compile()


# The parent graph: writes a text, then sends it through the review.
def write(state: State) -> dict:
    return {"text": model.invoke(f"Write one line: {state['request']}").text}


builder = StateGraph(State)
builder.add_node(write)
builder.add_node("review", review)  # a compiled graph is a node
builder.add_edge(START, "write")
builder.add_edge("write", "review")
builder.add_edge("review", END)
graph = builder.compile()

inputs = {"request": "tell a customer their order ships today"}
for namespace, update in graph.stream(inputs, stream_mode="updates",
                                      subgraphs=True):
    where = "inside review" if namespace else "parent"
    print(f"{where:13} {update}")
