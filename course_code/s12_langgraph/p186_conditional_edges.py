# Prompt #186 - add_conditional_edges
# Three customer messages, each routed to the right team.

from typing import Literal, TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

Team = Literal["orders", "returns", "other"]


class Category(BaseModel):
    team: Team


classifier = init_chat_model("anthropic:claude-haiku-5-5")
classifier = classifier.with_structured_output(Category)


class State(TypedDict):
    message: str
    team: str
    reply: str


def classify(state: State) -> dict:
    category = classifier.invoke(
        f"Which team should handle this message?\n{state['message']}")
    return {"team": category.team}


def route(state: State) -> Team:  # returns the NAME of the next node
    return state["team"]


def orders(state: State) -> dict:
    return {"reply": "Orders team: we're checking where your parcel is."}


def returns(state: State) -> dict:
    return {"reply": "Returns team: here is your free return label."}


def other(state: State) -> dict:
    return {"reply": "Thanks! A person will answer within 24 hours."}


builder = StateGraph(State)
builder.add_node(classify)
for node in [orders, returns, other]:
    builder.add_node(node)
    builder.add_edge(node.__name__, END)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route)  # targets from the Literal
graph = builder.compile()

for message in ["My parcel hasn't arrived yet.",
                "The book I got has a torn cover.",
                "Can I host my book club in your shop?"]:
    result = graph.invoke({"message": message})
    print(f"> {message}\n  [{result['team']}] {result['reply']}")
