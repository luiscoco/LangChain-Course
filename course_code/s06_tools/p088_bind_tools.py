# Prompt #88 - bind_tools and tool_calls
# Run prompts: "What is 37 times 41?", "How long is the word 'serendipity'?",
#              "Say hi!"

from langchain.chat_models import init_chat_model
from langchain.tools import tool


@tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


@tool
def word_length(word: str) -> int:
    """Count the letters in one word."""
    return len(word)


model = init_chat_model("anthropic:claude-haiku-5-5")
model_with_tools = model.bind_tools([multiply, word_length])

questions = ["What is 37 times 41?",
             "How long is the word 'serendipity'?",
             "Say hi!"]
for question in questions:
    response = model_with_tools.invoke(question)
    if response.tool_calls:  # the model wants a tool: it does NOT run it
        for call in response.tool_calls:
            print(f"{question:<36} -> {call['name']}({call['args']})")
    else:
        print(f"{question:<36} -> text: {response.text}")
