# Prompt #183 - START, END and compile
# Draw the graph, run it (one node calls a real model),
# and see compile() catch a typo.

from typing import TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph

model = init_chat_model("anthropic:claude-haiku-5-5")


class State(TypedDict):
    text: str


def clean(state: State) -> dict:
    return {"text": " ".join(state["text"].split())}


def shout(state: State) -> dict:  # a node can call a model like any function
    reply = model.invoke(f"Rewrite as one short excited slogan: {state['text']}")
    return {"text": reply.text}


builder = StateGraph(State)
builder.add_node(clean)  # the function name becomes the node name
builder.add_node(shout)
builder.add_edge(START, "clean")  # START: where every run begins
builder.add_edge("clean", "shout")
builder.add_edge("shout", END)  # END: where it stops
graph = builder.compile()  # checks the graph and makes it runnable

graph.get_graph().print_ascii()
print(graph.invoke({"text": "  welcome   to lumen books "}))

broken = StateGraph(State)
broken.add_node(clean)
broken.add_edge(START, "clean")
broken.add_edge("clean", "shoot")  # a typo
try:
    broken.compile()
except ValueError as error:
    print("compile error:", error)
