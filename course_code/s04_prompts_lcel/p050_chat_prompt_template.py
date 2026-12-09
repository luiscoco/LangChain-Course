# Prompt #50 - ChatPromptTemplate with variables
# Run prompt: a "chef" system message and "How do I boil an egg?"

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate

# A chat template: a list of messages, each with its own variables.
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a {role}. Answer in at most {words} words."),
    ("human", "{question}"),
])

messages = prompt.invoke({
    "role": "friendly chef",
    "words": 25,
    "question": "How do I boil an egg?",
})
for message in messages.to_messages():
    print(f"{message.type:<7} {message.text}")

model = init_chat_model("anthropic:claude-haiku-5-5")
print("answer ", model.invoke(messages).text)
