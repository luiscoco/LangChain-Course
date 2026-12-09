# Prompt #203 - The multi-agent patterns compared
# Every model call sends ALL tool schemas. Anthropic's token-counting API
# (free, no answer generated) counts them for one big agent, and for a
# supervisor with three specialists.

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langchain_core.tools import StructuredTool

TEAMS = {
    "orders": ["order_status", "cancel_order", "change_address", "refund"],
    "catalogue": ["search_books", "book_details", "check_stock", "reserve"],
    "events": ["list_events", "book_seat", "cancel_seat", "event_details"],
}


def make_tool(name: str, team: str) -> StructuredTool:
    def run(request: str) -> str:
        return "..."
    words = name.replace("_", " ")
    return StructuredTool.from_function(
        run, name=name, description=f"Use this to {words} for a Lumen Books "
        f"customer. Part of the {team} tools. Give the full request.")


model = init_chat_model("anthropic:claude-haiku-5-5")
QUESTION = [HumanMessage("Where is my order 1042?")]


def tokens(tools: list[StructuredTool]) -> int:
    """Input tokens of one call with these tools: real, counted by the API."""
    return model.get_num_tokens_from_messages(QUESTION, tools=tools)


all_tools = [make_tool(n, team) for team, names in TEAMS.items()
             for n in names]
supervisor_tools = [make_tool(f"ask_{team}", team) for team in TEAMS]
specialist_tools = [make_tool(n, "orders") for n in TEAMS["orders"]]

print(f"one agent:   {len(all_tools):2} tools, {tokens(all_tools)} tokens")
print(f"supervisor:  {len(supervisor_tools):2} tools, "
      f"{tokens(supervisor_tools)} tokens")
print(f"specialist:  {len(specialist_tools):2} tools, "
      f"{tokens(specialist_tools)} tokens")
