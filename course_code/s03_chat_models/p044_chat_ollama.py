# Prompt #44 - ChatOllama for local models
# Needs Ollama running (ollama.com), then:  ollama pull llama3.2  and  pip install langchain-ollama
# Run prompt: "What is a virtual environment? One sentence." on a local and a cloud model

from langchain.chat_models import init_chat_model
from langchain_ollama import ChatOllama

local = ChatOllama(model="llama3.2")  # on your computer: free, private, offline
cloud = init_chat_model("anthropic:claude-haiku-5-5")
# The same local model by string:  init_chat_model("ollama:llama3.2")

question = "What is a virtual environment? One sentence."
for name, model in [("local", local), ("cloud", cloud)]:
    print(f"{name}: {model.invoke(question).text}")
