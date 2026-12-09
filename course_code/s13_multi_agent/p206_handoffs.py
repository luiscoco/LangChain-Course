# Prompt #206 - Handoffs with Command
# Run prompts: "Do you have Dune?", then "My copy of Emma arrived damaged,
# order 1042." The sales assistant hands the customer to returns.

from typing import NotRequired

from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import wrap_model_call
from langchain.messages import SystemMessage, ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from shop_tools import search_books


class SupportState(AgentState):
    team: NotRequired[str]  # who is talking to the customer now


def handoff(team: str, runtime: ToolRuntime) -> Command:
    """A tool result that ALSO changes the state: the team takes over."""
    note = ToolMessage(f"Transferred to the {team} team.",
                       tool_call_id=runtime.tool_call_id)
    return Command(update={"team": team, "messages": [note]})


@tool
def transfer_to_returns(runtime: ToolRuntime) -> Command:
    """Hand the customer to the returns team (damaged or unwanted books)."""
    return handoff("returns", runtime)


@tool
def transfer_to_sales(runtime: ToolRuntime) -> Command:
    """Hand the customer to the sales team (finding and buying books)."""
    return handoff("sales", runtime)


@tool
def return_label(order_id: str) -> str:
    """Email the customer a free return label for an order."""
    return f"Label RL-{order_id} sent by email."


TEAMS = {  # each team: its own instructions and its own tools
    "sales": ("You are Lumen Books' sales assistant. For returns or damaged "
              "books, transfer to returns.", [search_books, transfer_to_returns]),
    "returns": ("You handle returns: apologise, then send a return label. For "
                "anything else, transfer to sales.",
                [return_label, transfer_to_sales]),
}


@wrap_model_call
def current_team(request, handler):
    prompt, tools = TEAMS[request.state.get("team", "sales")]
    return handler(request.override(system_message=SystemMessage(prompt),
                                    tools=tools))


agent = create_agent(
    "anthropic:claude-haiku-5-5",
    tools=[search_books, return_label, transfer_to_returns, transfer_to_sales],
    state_schema=SupportState, middleware=[current_team],
    checkpointer=InMemorySaver())

config = {"configurable": {"thread_id": "customer-7"}}
for text in ["Do you have Dune?",
             "My copy of Emma arrived damaged, order 1042."]:
    result = agent.invoke({"messages": [("user", text)]}, config)
    team = result.get("team", "sales")
    print(f"> {text}\n  [{team}] {result['messages'][-1].text}")
