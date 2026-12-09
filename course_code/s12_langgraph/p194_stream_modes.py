# Prompt #194 - Stream modes: values, updates and messages
# One small graph (write, then sign), streamed three ways.

from typing import TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph

model = init_chat_model("anthropic:claude-haiku-5-5")


class State(TypedDict):
    topic: str
    text: str


def write(state: State) -> dict:
    prompt = f"Write a slogan of 5 words or fewer about {state['topic']}."
    return {"text": model.invoke(prompt).text}


def sign(state: State) -> dict:
    return {"text": state["text"] + " - Lumen Books"}


builder = StateGraph(State)
builder.add_node(write)
builder.add_node(sign)
builder.add_edge(START, "write")
builder.add_edge("write", "sign")
builder.add_edge("sign", END)
graph = builder.compile()
inputs = {"topic": "winter reading"}

for mode in ["values", "updates"]:
    print(f"--- {mode}")
    for chunk in graph.stream(inputs, stream_mode=mode):
        print(chunk)

print("--- messages")
for token, metadata in graph.stream(inputs, stream_mode="messages"):
    print(f"{token.text}|", end="")  # tokens, as the model writes them
print(f"\n(from the node '{metadata['langgraph_node']}')")
