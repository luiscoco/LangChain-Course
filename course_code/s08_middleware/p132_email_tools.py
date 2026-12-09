# Prompt #132 - Project: drafting and sending tools
# Run this file to test the two tools alone,
# then see what a real model asks for first.

from langchain.tools import ToolException, tool

CONTACTS = {"marta": "marta.ruiz@nortefoods.example",
            "tom": "tom.reyes@lumenbooks.example"}
SENT = []  # our pretend outbox: a real app would use SMTP or an email API


@tool
def find_contact(name: str) -> str:
    """Find the email address of a contact by first name."""
    address = CONTACTS.get(name.strip().lower())
    if address is None:
        raise ToolException(f"No contact named {name!r}. "
                            f"Known contacts: {', '.join(CONTACTS)}")
    return address


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """Send an email. Write the full subject and body yourself."""
    if to not in CONTACTS.values():  # a limit in code: only known contacts
        raise ToolException(f"{to} is not a known contact. Use find_contact.")
    SENT.append({"to": to, "subject": subject, "body": body})
    return f"Email sent to {to}."


find_contact.handle_tool_error = True
send_email.handle_tool_error = True

if __name__ == "__main__":
    print(find_contact.invoke({"name": "Marta"}))
    print(find_contact.invoke({"name": "Zoe"}))
    print(send_email.invoke({"to": "someone@evil.example", "subject": "Hi",
                             "body": "..."}))
    print(send_email.invoke({"to": "marta.ruiz@nortefoods.example",
                             "subject": "Test", "body": "Hello!"}))
    print("outbox:", [email["to"] for email in SENT])

    # One model call: with no address given, it should look the contact up first.
    from langchain.chat_models import init_chat_model
    model = init_chat_model("anthropic:claude-haiku-5-5")
    model = model.bind_tools([find_contact, send_email])
    reply = model.invoke("Email Tom to say the meeting moved to 3 pm.")
    print("model asks:", [(c["name"], c["args"]) for c in reply.tool_calls])
