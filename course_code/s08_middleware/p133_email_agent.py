# Prompt #133 - Project: approval before sending
# Run prompt: "Email Marta that her invoice INV-2026-0157 has a wrong line."
# You approve, edit or reject the email in the terminal.

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from p132_email_tools import SENT, find_contact, send_email

SYSTEM = """You write short, polite business emails for Lumen Books.
Find the address with find_contact, then call send_email.
Sign as "Lumen Books"."""

agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[find_contact, send_email],
    system_prompt=SYSTEM,
    middleware=[HumanInTheLoopMiddleware(interrupt_on={
        "send_email": {"allowed_decisions": ["approve", "edit", "reject"]}})],
    checkpointer=InMemorySaver(),
)


def review(args: dict) -> dict:
    """Show the draft to a person and turn their answer into a decision."""
    print(f"\nTo: {args['to']}\nSubject: {args['subject']}\n\n{args['body']}\n")
    choice = input("[a]pprove, [e]dit subject, [r]eject? ").strip().lower()
    if choice == "a":
        return {"type": "approve"}
    if choice == "e":
        subject = input("New subject: ")
        return {"type": "edit", "edited_action": {
            "name": "send_email", "args": {**args, "subject": subject}}}
    return {"type": "reject", "message": input("Why? ")}


config = {"configurable": {"thread_id": "email-1"}}
result = agent.invoke({"messages": [("user", "Email Marta that her invoice "
                                     "INV-2026-0157 has a wrong line.")]}, config)

while "__interrupt__" in result:  # paused: a person must decide
    requests = result["__interrupt__"][0].value["action_requests"]
    decisions = [review(request["args"]) for request in requests]
    result = agent.invoke(Command(resume={"decisions": decisions}), config)

print("agent:", result["messages"][-1].text)
print("emails sent:", len(SENT))
