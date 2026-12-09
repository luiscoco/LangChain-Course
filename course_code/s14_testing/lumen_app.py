"""The Lumen Books app that Section 14 tests and evaluates (fake data, no API).

Every build_... function takes the model as an argument. The real app passes
Claude; a test passes a fake model. That one choice makes the app testable.
"""
from typing import Literal, TypedDict

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

BOOKS = {"dune": ("Dune", 3, 18.90), "emma": ("Emma", 0, 9.50),
         "kindred": ("Kindred", 5, 14.00)}
ORDERS = {"1042": "shipped on 2 December, arrives on Friday",
          "1043": "being packed, ships tomorrow"}
SYSTEM_PROMPT = ("You are Lumen Books' assistant. Use the tools for stock and "
                 "orders. We open Mon-Fri 10:00-20:00, Sat 10:00-21:00 and "
                 "Sun 10:00-14:00. Answer in one or two short sentences.")


@tool
def check_stock(title: str) -> str:
    """Check whether Lumen Books has a book in stock, and its price."""
    book = BOOKS.get(title.strip().lower())
    if book is None:
        return f"'{title}' is not in our catalogue."
    name, copies, price = book
    return f"{name}: {copies} in stock, {price:.2f} EUR"


@tool
def order_status(order_id: str) -> str:
    """Get the status of a Lumen Books order by its number."""
    return ORDERS.get(order_id.strip("# "), "order not found")


def build_reply_chain(model):
    """A chain that writes a short reply to a customer message."""
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You write short, friendly replies for Lumen Books."),
        ("user", "{message}"),
    ])
    return prompt | model | StrOutputParser()


def build_agent(model, system_prompt: str = SYSTEM_PROMPT, **options):
    """The shop agent. model: a model object or a "provider:model" string.
    options go to create_agent: checkpointer=..., middleware=[...]."""
    return create_agent(model, tools=[check_stock, order_status],
                        system_prompt=system_prompt, **options)


class Category(BaseModel):
    team: Literal["orders", "returns", "other"]


class Ticket(TypedDict, total=False):
    message: str
    team: str
    priority: str


def priority(state: Ticket) -> dict:
    """A plain node: no model, so it is easy to test."""
    urgent = state["team"] == "returns" or "refund" in state["message"].lower()
    return {"priority": "high" if urgent else "normal"}


def build_router(model):
    """A graph: the model picks a team, then plain code sets the priority."""
    classifier = model.with_structured_output(Category)

    def classify(state: Ticket) -> dict:
        category = classifier.invoke(
            f"Which team should handle this message?\n{state['message']}")
        return {"team": category.team}

    builder = StateGraph(Ticket)
    builder.add_node(classify)
    builder.add_node(priority)
    builder.add_edge(START, "classify")
    builder.add_edge("classify", "priority")
    builder.add_edge("priority", END)
    return builder.compile()
