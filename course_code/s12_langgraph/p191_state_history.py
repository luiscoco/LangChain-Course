# Prompt #191 - get_state and get_state_history
# No model call: a 3-step order graph, then its saved checkpoints.

from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph


class Order(TypedDict):
    status: str


def pay(order: Order) -> dict:
    return {"status": "paid"}


def pack(order: Order) -> dict:
    return {"status": "packed"}


def ship(order: Order) -> dict:
    return {"status": "shipped"}


builder = StateGraph(Order)
for step in [pay, pack, ship]:
    builder.add_node(step)
builder.add_edge(START, "pay")
builder.add_edge("pay", "pack")
builder.add_edge("pack", "ship")
builder.add_edge("ship", END)
graph = builder.compile(checkpointer=InMemorySaver())

config = {"configurable": {"thread_id": "order-1042"}}
graph.invoke({"status": "new"}, config)

state = graph.get_state(config)  # the latest checkpoint
print("now:", state.values, "next:", state.next)

print("history, newest first:")
history = list(graph.get_state_history(config))
for snapshot in history:
    print(f"  step {snapshot.metadata['step']:2}: {snapshot.values}, "
          f"next {snapshot.next}")

after_pay = next(s for s in history if s.next == ("pack",))
print("replay from 'pack':", graph.invoke(None, after_pay.config))
