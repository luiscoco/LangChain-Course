# Prompt #207 - A router to specialist agents
# Run prompt: "Is Kindred in stock, and has order 1043 shipped yet?"

import operator
from typing import Annotated, Literal, TypedDict

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.graph import END, START, StateGraph
from langgraph.types import Send
from pydantic import BaseModel, Field

from shop_tools import order_status, search_books


class Route(BaseModel):
    team: Literal["catalogue", "orders"]
    question: str = Field(description="The part of the message for this "
                                      "team, as a complete question.")


class Routes(BaseModel):
    routes: list[Route]


router = init_chat_model("anthropic:claude-haiku-5-5")
router = router.with_structured_output(Routes)
SPECIALISTS = {
    "catalogue": create_agent("anthropic:claude-haiku-5-5",
                              tools=[search_books]),
    "orders": create_agent("anthropic:claude-haiku-5-5",
                           tools=[order_status]),
}


class State(TypedDict):
    message: str
    answers: Annotated[list[str], operator.add]


class Job(TypedDict):
    team: str
    question: str


def route(state: State) -> list[Send]:  # ONE cheap model call decides
    routes = router.invoke(f"Split this message for the teams catalogue "
                           f"and orders:\n{state['message']}").routes
    return [Send("specialist", {"team": r.team, "question": r.question})
            for r in routes]


def specialist(job: Job) -> dict:
    agent = SPECIALISTS[job["team"]]
    result = agent.invoke({"messages": [("user", job["question"])]})
    return {"answers": [f"[{job['team']}] {result['messages'][-1].text}"]}


builder = StateGraph(State)
builder.add_node(specialist)
builder.add_conditional_edges(START, route, ["specialist"])
builder.add_edge("specialist", END)
graph = builder.compile()

message = "Is Kindred in stock, and has order 1043 shipped yet?"
print(f"> {message}")
for answer in graph.invoke({"message": message})["answers"]:
    print(f"  {answer}")
