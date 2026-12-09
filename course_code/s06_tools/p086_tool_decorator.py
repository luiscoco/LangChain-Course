# Prompt #86 - The @tool decorator
# Run prompt: "How many words are in: the quick brown fox jumps?"

from langchain.chat_models import init_chat_model
from langchain.tools import tool


@tool
def word_count(text: str) -> int:
    """Count the words in a text."""
    return len(text.split())


# @tool turned the function into a tool object:
print(type(word_count).__name__)
print("name:       ", word_count.name)
print("description:", word_count.description)

# A tool is a Runnable: call it with a dict of arguments.
print("result:     ", word_count.invoke({"text": "Tools are just functions"}))

# A real model reads name + description and asks for the tool (Lecture 45):
model = init_chat_model("anthropic:claude-haiku-5-5").bind_tools([word_count])
reply = model.invoke("How many words are in: the quick brown fox jumps?")
print("model asks: ", reply.tool_calls[0]["args"])
print("tool says:  ", word_count.invoke(reply.tool_calls[0]["args"]))
