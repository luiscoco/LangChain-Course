from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")

response = model.invoke("Say hello to a new LangChain student in one sentence.")
print(response.text)
