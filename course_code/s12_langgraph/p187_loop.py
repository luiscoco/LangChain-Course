# Prompt #187 - A loop with a stop condition
# Write a tagline, check it, retry with feedback. Stop when OK or at 3 tries.

from typing import TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph

model = init_chat_model("anthropic:claude-haiku-5-5")
MAX_LENGTH, MAX_TRIES = 20, 3


class State(TypedDict):
    product: str
    tagline: str
    feedback: str
    tries: int


def write(state: State) -> dict:
    prompt = (f"Write an English tagline for {state['product']}. "
              "Reply with the tagline only.")
    if state.get("feedback"):
        prompt += f"\nYour last try was rejected: {state['feedback']}"
    tagline = model.invoke(prompt).text
    tries = state.get("tries", 0) + 1
    print(f"try {tries}: {tagline} ({len(tagline)} characters)")
    return {"tagline": tagline, "tries": tries}


def check(state: State) -> dict:  # a check in plain Python
    if len(state["tagline"]) > MAX_LENGTH:
        return {"feedback": f"it has {len(state['tagline'])} characters, "
                            f"the limit is {MAX_LENGTH}."}
    return {"feedback": ""}


def next_step(state: State) -> str:
    if state["feedback"] and state["tries"] < MAX_TRIES:
        return "write"  # loop back
    return END  # good enough, or out of tries


builder = StateGraph(State)
builder.add_node(write)
builder.add_node(check)
builder.add_edge(START, "write")
builder.add_edge("write", "check")
builder.add_conditional_edges("check", next_step, ["write", END])
graph = builder.compile()

result = graph.invoke({"product": "Lumen Books, a small bookshop in Madrid"})
print("final:", result["tagline"])
