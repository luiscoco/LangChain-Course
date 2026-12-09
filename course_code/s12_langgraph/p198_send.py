# Prompt #198 - Map-reduce with Send
# One summary per review, in parallel, however many reviews there are.

import operator
from typing import Annotated, TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

haiku = init_chat_model("anthropic:claude-haiku-5-5")


class State(TypedDict):
    reviews: list[str]
    summaries: Annotated[list[str], operator.add]  # the results are joined
    verdict: str


class OneReview(TypedDict):  # what each parallel run receives
    review: str


def fan_out(state: State) -> list[Send]:  # map: one Send per review
    return [Send("summarize", {"review": text}) for text in state["reviews"]]


def summarize(state: OneReview) -> dict:
    prompt = f"Summarize this book review in 3 words:\n{state['review']}"
    return {"summaries": [haiku.invoke(prompt).text]}


def verdict(state: State) -> dict:  # reduce: one look at all the results
    prompt = ("Readers said: " + "; ".join(state["summaries"])
              + "\nGive a one-line verdict on the book.")
    return {"verdict": haiku.invoke(prompt).text}


builder = StateGraph(State)
builder.add_node(summarize)
builder.add_node(verdict)
builder.add_conditional_edges(START, fan_out, ["summarize"])
builder.add_edge("summarize", "verdict")
builder.add_edge("verdict", END)
graph = builder.compile()

result = graph.invoke({"reviews": [
    "Couldn't put it down, the world-building is incredible.",
    "Slow start, but the second half is brilliant.",
    "Too long for me. Great characters though.",
]})
print("summaries:", result["summaries"])
print("verdict:", result["verdict"])
