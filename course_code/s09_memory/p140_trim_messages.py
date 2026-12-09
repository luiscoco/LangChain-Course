# Prompt #140 - trim_messages
# Run prompt: a 6-message chat, then "What is my name?"
# (the model only sees the end of the chat)

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_model_call
from langchain.messages import trim_messages

history = [
    ("user", "Hi, I'm Ana."),
    ("assistant", "Hi Ana! How can I help?"),
    ("user", "I'm looking for a gift for my dad."),
    ("assistant", "Nice! What does he like to read?"),
    ("user", "History, especially ancient Rome."),
    ("assistant", "Then try SPQR by Mary Beard."),
]


def last_part(messages):
    return trim_messages(
        messages, max_tokens=60,           # keep about 60 tokens...
        strategy="last",                   # ...from the end
        token_counter="approximate",       # fast: counts characters
        start_on="human",                  # never start with an AI message
    )


for message in last_part(history):  # on its own: no model call
    print(f"  kept: {message.type}: {message.text}")


@wrap_model_call
def short_window(request, handler):
    """The model sees the last messages; the history itself is not changed."""
    short = last_part(request.messages)
    print(f"  model sees {len(short)} of {len(request.messages)} messages")
    return handler(request.override(messages=short))


agent = create_agent("anthropic:claude-haiku-5-5", tools=[],
                     middleware=[short_window])
result = agent.invoke({"messages": history + [("user", "What is my name?")]})
print(result["messages"][-1].text)
