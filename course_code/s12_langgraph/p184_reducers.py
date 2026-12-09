# Prompt #184 - Reducers with Annotated
# No model call: two nodes write the same keys, with and without a reducer.

import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


def keep_last_3(old: list[str], new: list[str]) -> list[str]:
    """A reducer of your own: join the lists, keep the 3 newest items."""
    return (old + new)[-3:]


class State(TypedDict):
    status: str  # no reducer: each update REPLACES it
    log: Annotated[list[str], operator.add]  # lists are joined
    recent: Annotated[list[str], keep_last_3]  # your own rule


def pack(state: State) -> dict:
    return {"status": "packed", "log": ["packed"], "recent": ["packed"]}


def ship(state: State) -> dict:
    return {"status": "shipped", "log": ["shipped"], "recent": ["shipped"]}


builder = StateGraph(State)
builder.add_node(pack)
builder.add_node(ship)
builder.add_edge(START, "pack")
builder.add_edge("pack", "ship")
builder.add_edge("ship", END)
graph = builder.compile()

result = graph.invoke({"status": "ordered", "log": ["ordered"],
                       "recent": ["viewed", "in cart", "ordered"]})
for key, value in result.items():
    print(f"{key:7} {value}")
