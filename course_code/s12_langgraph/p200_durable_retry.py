# Prompt #200 - Durable execution and retry policies
# A flaky API is retried; after a crash, the run resumes from the last
# checkpoint and finished steps (and paid model calls) are NOT run again.

from typing import TypedDict

from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import RetryPolicy

model = init_chat_model("anthropic:claude-haiku-5-5")
attempts = 0
crashed = False


class State(TypedDict):
    file: str
    prices: str
    report: str


def download(state: State) -> dict:
    print("download: done (slow, 10 minutes)")
    return {"file": "catalogue.csv"}


def fetch_prices(state: State) -> dict:
    global attempts
    attempts += 1
    print(f"fetch_prices: attempt {attempts}")
    if attempts < 3:
        raise ConnectionError("the price API timed out")  # flaky
    return {"prices": "1,240 prices"}


def report(state: State) -> dict:
    global crashed
    if not crashed:
        crashed = True
        raise RuntimeError("the computer lost power")  # a simulated crash
    facts = f"{state['file']}: {state['prices']}"
    reply = model.invoke(f"One short sentence for the team: loaded {facts}.")
    print("report: done")
    return {"report": reply.text}


builder = StateGraph(State)
builder.add_node(download)
builder.add_node(fetch_prices, retry_policy=RetryPolicy(
    max_attempts=3, initial_interval=0.5, retry_on=ConnectionError))
builder.add_node(report)
builder.add_edge(START, "download")
builder.add_edge("download", "fetch_prices")
builder.add_edge("fetch_prices", "report")
builder.add_edge("report", END)
graph = builder.compile(checkpointer=InMemorySaver())  # SqliteSaver on disk

config = {"configurable": {"thread_id": "nightly-job"}}
try:
    graph.invoke({}, config)
except RuntimeError as error:
    print(f"CRASH: {error}. Next step: {graph.get_state(config).next}")

result = graph.invoke(None, config)  # None = resume from the checkpoint
print(result["report"])
