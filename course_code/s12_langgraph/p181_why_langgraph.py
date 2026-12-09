# Prompt #181 - When a graph beats an agent or a chain
# A support workflow with fixed steps and one decision: a small graph.

from typing import Literal, TypedDict

from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph

model = init_chat_model("anthropic:claude-haiku-5-5")


class Ticket(TypedDict):  # the data that moves through the steps
    message: str
    kind: str
    reply: str


def classify(ticket: Ticket) -> dict:
    kind = model.invoke("Is this message a REFUND request or a QUESTION? "
                        f"Reply with one word.\n\n{ticket['message']}").text
    return {"kind": kind.strip().lower()}


def route(ticket: Ticket) -> Literal["refund", "answer"]:
    return "refund" if ticket["kind"] == "refund" else "answer"  # YOUR rule


def refund(ticket: Ticket) -> dict:
    return {"reply": "Refund request sent to the shop manager."}  # no model


SHOP = ("You answer customers of Lumen Books, a bookshop in Madrid. Facts: "
        "gift cards from 10 to 100 EUR, in the shop or online; "
        "open Monday to Saturday, 10:00 to 20:00. Answer in one sentence.")


def answer(ticket: Ticket) -> dict:
    reply = model.invoke([("system", SHOP), ("human", ticket["message"])])
    return {"reply": reply.text}


builder = StateGraph(Ticket)
builder.add_node(classify)
builder.add_node(refund)
builder.add_node(answer)
builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route)
builder.add_edge("refund", END)
builder.add_edge("answer", END)
graph = builder.compile()

for message in ["I want my money back for order 1042.",
                "Do you sell gift cards?"]:
    result = graph.invoke({"message": message})
    print(f"> {message}\n  {result['kind']}: {result['reply']}")
