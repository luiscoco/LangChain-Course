# Prompt #25 - Decorators from zero
# Run prompt: "What is 17 times 23?"

from langchain.chat_models import init_chat_model
from langchain.tools import tool


# A decorator is a function that takes a function and gives back a new one.
def shout(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs).upper()
    return wrapper


@shout  # the same as: greet = shout(greet)
def greet(name: str) -> str:
    return f"hello, {name}"


print(greet("ana"))


# LangChain's @tool is a decorator too: it turns a function into a tool object.
@tool
def multiply(a: int, b: int) -> int:
    """Multiply two whole numbers."""
    return a * b


print(type(multiply).__name__)
print(multiply.invoke({"a": 6, "b": 7}))

# A tool object is something a real model can ask for:
model = init_chat_model("anthropic:claude-haiku-5-5").bind_tools([multiply])
call = model.invoke("What is 17 times 23?").tool_calls[0]
print("Model asks:", call["name"], call["args"])
print("Tool result:", multiply.invoke(call["args"]))
