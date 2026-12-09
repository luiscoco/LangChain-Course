# Prompt #35 - Shortcut formats: tuples and dicts
# Run prompt: "Capital of France?" sent in three formats

from langchain.chat_models import init_chat_model
from langchain_core.messages import convert_to_messages

as_tuples = [("system", "Answer in one word."), ("human", "Capital of France?")]
as_dicts = [
    {"role": "system", "content": "Answer in one word."},
    {"role": "user", "content": "Capital of France?"},
]

# LangChain turns every format into the same message objects:
for message in convert_to_messages(as_tuples):
    print(type(message).__name__, "->", message.text)
same = convert_to_messages(as_tuples) == convert_to_messages(as_dicts)
print("Same messages:", same)

model = init_chat_model("anthropic:claude-haiku-5-5")
print(model.invoke(as_tuples).text)
print(model.invoke(as_dicts).text)
print(model.invoke("Capital of France? One word.").text)  # a plain string
