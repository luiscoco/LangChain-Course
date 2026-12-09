# Prompt #51 - MessagesPlaceholder
# Run prompt: an earlier chat about learning LangChain, then "What am I learning?"

from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a friendly assistant. Be brief."),
    MessagesPlaceholder("history"),  # a whole list of messages goes here
    ("human", "{question}"),
])

history = [
    HumanMessage("I'm learning LangChain."),
    AIMessage("Great choice! How can I help?"),
]

messages = prompt.invoke({"history": history, "question": "What am I learning?"})
print(len(messages.to_messages()), "messages are sent")

model = init_chat_model("anthropic:claude-haiku-5-5")
print(model.invoke(messages).text)
