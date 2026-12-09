# Prompt #216 - Project, step 4: orchestrating the team
# Planner -> one searcher per sub-question, in parallel -> writer.

import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

from p213_planner import QUESTION, plan
from p214_searcher import Findings, research
from p215_writer import write_report


class State(TypedDict):
    question: str
    sub_questions: list[str]
    findings: Annotated[list[Findings], operator.add]
    report: str


class Job(TypedDict):
    sub_question: str


def planner(state: State) -> dict:
    sub_questions = plan(state["question"])
    print(f"planner: {len(sub_questions)} sub-questions")
    return {"sub_questions": sub_questions}


def fan_out(state: State) -> list[Send]:
    return [Send("searcher", {"sub_question": q})
            for q in state["sub_questions"]]


def searcher(job: Job) -> dict:
    findings = research(job["sub_question"])
    print(f"searcher: {job['sub_question']} ({len(findings.sources)} sources)")
    return {"findings": [findings]}


def writer(state: State) -> dict:
    print(f"writer: {len(state['findings'])} sets of findings")
    return {"report": write_report(state["question"], state["findings"])}


builder = StateGraph(State)
builder.add_node(planner)
builder.add_node(searcher)
builder.add_node(writer)
builder.add_edge(START, "planner")
builder.add_conditional_edges("planner", fan_out, ["searcher"])
builder.add_edge("searcher", "writer")  # waits for every searcher
builder.add_edge("writer", END)
team = builder.compile()

if __name__ == "__main__":
    result = team.invoke({"question": QUESTION})
    print("\n" + result["report"])
