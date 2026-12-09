# Prompt #34 - Message classes
# Run prompt: a pirate system message, then "My name is Ana." ... "What is my name?"

from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage, HumanMessage, SystemMessage

model = init_chat_model("anthropic:claude-haiku-5-5")

messages = [
    SystemMessage("You are a pirate. Answer in one short sentence."),
    HumanMessage("My name is Ana."),
    AIMessage("Ahoy, Ana! Welcome aboard."),  # an earlier answer
    HumanMessage("What is my name?"),
]

response = model.invoke(messages)  # the model reads the whole list

for message in messages + [response]:
    print(f"{message.type:<7} {message.text}")
