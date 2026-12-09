# Prompt #143 - Context for security: only the user's own data
# Run prompts (as Ana): "List my notes." and "Read note #2." (note 2 is Leo's)

from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.tools import ToolException, ToolRuntime, tool

NOTES = {  # note id -> (owner, text)
    1: ("ana", "Call the printer about the invoice."),
    2: ("leo", "Salary review: ask for 10% more."),
    3: ("ana", "Order more copies of Dune."),
}


@dataclass
class User:
    user_id: str  # from your login


@tool
def list_notes(runtime: ToolRuntime[User]) -> str:
    """List the ids and first words of the user's notes."""
    me = runtime.context.user_id
    return "\n".join(f"#{note_id}: {text[:20]}..."
                     for note_id, (owner, text) in NOTES.items() if owner == me)


@tool
def read_note(note_id: int, runtime: ToolRuntime[User]) -> str:
    """Read one of the user's notes by its id."""
    owner, text = NOTES.get(note_id, (None, ""))
    if owner != runtime.context.user_id:  # the id came from the model: check it
        raise ToolException(f"Note #{note_id} not found.")  # don't say it exists
    return text


read_note.handle_tool_error = True

agent = create_agent("anthropic:claude-haiku-5-5",
                     tools=[list_notes, read_note], context_schema=User)

for question in ["List my notes.", "Read note #2."]:
    result = agent.invoke({"messages": [("user", question)]},
                          context=User("ana"))
    tool_result = [m for m in result["messages"] if m.type == "tool"][-1]
    print(f"> {question}\n  tool: {tool_result.content!r}")
    print(f"  agent: {result['messages'][-1].text}")
