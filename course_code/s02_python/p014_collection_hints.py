# Prompt #14 - list, dict and X | None type hints
# Run prompt: "What is the average of 7.5, 9 and 8?"

from langchain.chat_models import init_chat_model


def average(scores: list[float]) -> float:
    """Return the average of a list of scores."""
    return sum(scores) / len(scores)


def find_email(emails: dict[str, str], name: str) -> str | None:
    return emails.get(name)  # None when the name is not there


print(average([7.5, 9.0, 8.0]))
print(find_email({"ana": "ana@example.com"}, "ana"))
print(find_email({"ana": "ana@example.com"}, "luis"))

# LangChain messages often travel as a list of dicts like these:
messages: list[dict[str, str]] = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello!"},
]
for message in messages:
    print(f"{message['role']:<7} {message['content']}")

# list[float] tells the model to send a real list of numbers:
model = init_chat_model("anthropic:claude-haiku-5-5").bind_tools([average])
call = model.invoke("What is the average of 7.5, 9 and 8?").tool_calls[0]
print("The model sends:", call["args"])
print("Average:", average(**call["args"]))
