# Prompt #197 - Fan-out and fan-in
# Three checks run in parallel, then one node joins them with a real model.

import operator
import time
from typing import Annotated, TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph

model = init_chat_model("anthropic:claude-haiku-5-5")


class State(TypedDict):
    isbn: str
    checks: Annotated[list[str], operator.add]  # parallel writes are joined
    summary: str


def stock(state: State) -> dict:
    time.sleep(0.5)  # each check is a slow API call
    return {"checks": ["stock: 3 copies"]}


def price(state: State) -> dict:
    time.sleep(0.5)
    return {"checks": ["price: 18.90 EUR"]}


def reviews(state: State) -> dict:
    time.sleep(0.5)
    return {"checks": ["reviews: 4.6 / 5"]}


def combine(state: State) -> dict:  # fan-in: runs once, with all three checks
    print(f"checks done after {time.perf_counter() - start:.1f} s, not 1.5")
    facts = "; ".join(sorted(state["checks"]))
    reply = model.invoke(f"One short sentence for a shop assistant: {facts}")
    return {"summary": f"{facts}\n{reply.text}"}


builder = StateGraph(State)
for check in [stock, price, reviews]:
    builder.add_node(check)
    builder.add_edge(START, check.__name__)  # fan-out: all three start
builder.add_node(combine)
builder.add_edge(["stock", "price", "reviews"], "combine")  # fan-in: waits
builder.add_edge("combine", END)
graph = builder.compile()

start = time.perf_counter()
result = graph.invoke({"isbn": "978-0441172719"})
print(result["summary"])
