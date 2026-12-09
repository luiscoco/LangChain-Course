# Prompt #195 - Custom stream events
# A slow node (one model call per book) reports its progress while it works.

from typing import TypedDict

from langchain.chat_models import init_chat_model
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph

STOCK = {"Dune": 3, "Emma": 0, "Kindred": 5}
model = init_chat_model("anthropic:claude-haiku-5-5")


class State(TypedDict):
    titles: list[str]
    in_stock: list[str]
    pitches: list[str]


def check_stock(state: State) -> dict:
    write = get_stream_writer()  # sends anything to stream_mode="custom"
    found = []
    for number, title in enumerate(state["titles"], start=1):
        write(f"checking {number}/{len(state['titles'])}: {title}")
        if STOCK.get(title, 0) > 0:
            found.append(title)
    pitches = []
    for title in found:  # each model call takes a second or two
        write(f"writing a pitch for {title}")
        reply = model.invoke(f"A 10-word pitch for the book {title}.")
        pitches.append(reply.text)
    return {"in_stock": found, "pitches": pitches}


builder = StateGraph(State)
builder.add_node(check_stock)
builder.add_edge(START, "check_stock")
builder.add_edge("check_stock", END)
graph = builder.compile()

inputs = {"titles": ["Dune", "Emma", "Kindred"]}
for mode, chunk in graph.stream(inputs, stream_mode=["custom", "updates"]):
    print(f"{mode:8} {chunk}")
