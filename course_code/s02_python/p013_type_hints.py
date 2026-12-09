# Prompt #13 - Type hints on variables and functions
# Run prompt: "What is 1234 plus 4321?"

from langchain.chat_models import init_chat_model

# A type hint says what type a value should have.
city: str = "Madrid"
population: int = 3_400_000


def add(a: int, b: int) -> int:
    """Add two whole numbers."""
    return a + b


print(add(2, 3))
print(add.__annotations__)  # the hints are stored, so tools can read them

# Python does NOT check hints when the code runs:
print(add("2", "3"))  # your editor warns you, but Python joins the texts

# Why hints matter: LangChain turns them into a schema the model reads.
model = init_chat_model("anthropic:claude-haiku-5-5").bind_tools([add])
call = model.invoke("What is 1234 plus 4321?").tool_calls[0]
print("The model asks for:", call["name"], call["args"])  # whole numbers
print("Result:", add(**call["args"]))
