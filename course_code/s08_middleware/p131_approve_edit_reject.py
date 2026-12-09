# Prompt #131 - Approving, editing and rejecting a tool call
# Run prompt: "Post on our social media that we open on Sunday." (3 times)

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command


@tool
def post_update(text: str) -> str:
    """Publish a short post on the shop's social media accounts."""
    return f"Posted: {text}"


agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[post_update],
    middleware=[HumanInTheLoopMiddleware(interrupt_on={
        "post_update": {"allowed_decisions": ["approve", "edit", "reject"]}})],
    checkpointer=InMemorySaver(),
)

decisions = {
    "approve": {"type": "approve"},
    "edit": {"type": "edit", "edited_action": {
        "name": "post_update",
        "args": {"text": "We're open this Sunday, 10:00-14:00! 📚"}}},
    "reject": {"type": "reject", "message": "No weekends."},
}

for thread, decision in enumerate(decisions.values(), start=1):
    config = {"configurable": {"thread_id": f"post-{thread}"}}
    result = agent.invoke({"messages": [
        ("user", "Post on our social media that we open on Sunday.")]}, config)
    draft = result["__interrupt__"][0].value["action_requests"][0]["args"]
    print(f"[{decision['type']}] model's draft: {draft['text']}")
    result = agent.invoke(Command(resume={"decisions": [decision]}), config)
    tool_result = [m for m in result["messages"] if m.type == "tool"][-1]
    print(f"  tool: {tool_result.content.splitlines()[-1][:72]}")  # last line
    print(f"  agent: {result['messages'][-1].text}")
