# Prompt #145 - Tools that update state
# Run prompts: "Add Dune and Cosmos to my list." and "Swap Dune for Sapiens."

from typing import Annotated

from langchain.agents import AgentState, create_agent
from langchain.messages import ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command


def apply_changes(books: list[str], changes: list[str]) -> list[str]:
    """A reducer: how an update is merged into the saved list."""
    books = list(books)
    for change in changes:  # "+Dune" adds Dune, "-Dune" removes it
        title = change[1:]
        if change.startswith("+") and title not in books:
            books.append(title)
        elif change.startswith("-") and title in books:
            books.remove(title)
    return books


class ReaderState(AgentState):
    reading_list: Annotated[list[str], apply_changes]


def change(text: str, runtime: ToolRuntime, note: str) -> Command:
    return Command(update={"reading_list": [text], "messages": [
        ToolMessage(note, tool_call_id=runtime.tool_call_id)]})


@tool
def add_book(title: str, runtime: ToolRuntime) -> Command:
    """Add a book to the user's reading list."""
    return change(f"+{title}", runtime, f"Added {title}.")


@tool
def remove_book(title: str, runtime: ToolRuntime) -> Command:
    """Remove a book from the user's reading list."""
    return change(f"-{title}", runtime, f"Removed {title}.")


agent = create_agent("anthropic:claude-haiku-5-5",
                     tools=[add_book, remove_book], state_schema=ReaderState,
                     checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "user-ana"}}

for question in ["Add Dune and Cosmos to my list.", "Swap Dune for Sapiens."]:
    result = agent.invoke({"messages": [("user", question)]}, config)
    print(f"> {question}\n  list: {result['reading_list']}")
