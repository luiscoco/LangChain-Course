# Prompt #30 - init_chat_model and invoke
# Run prompts: "My name is Ana. In one sentence, what is LangChain?" and "What is my name?"

from langchain.chat_models import init_chat_model

# 1. Create the model once: "provider:model-name"
model = init_chat_model("anthropic:claude-haiku-5-5")

# 2. invoke() sends your text and waits for the whole answer
response = model.invoke("My name is Ana. In one sentence, what is LangChain?")

# 3. The answer is an AIMessage; .text holds the words
print(response.text)

# A chat model has no memory: every invoke() starts from zero.
response = model.invoke("What is my name?")
print(response.text)
