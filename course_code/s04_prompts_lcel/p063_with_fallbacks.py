# Prompt #63 - with_fallbacks
# Run prompt: "Say hello in Japanese." - the first model fails on purpose

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

# The first model name does not exist, so every call to it fails.
primary = init_chat_model("anthropic:claude-no-such-model", max_retries=0)
backup = init_chat_model("anthropic:claude-haiku-5-5")

model = primary.with_fallbacks([backup])  # try primary, then backup

response = model.invoke("Say hello in Japanese.")
print(response.text)
print("Answered by:", response.response_metadata["model_name"])

# Fallbacks work inside chains too:
chain = ChatPromptTemplate.from_template("{q}") | model | StrOutputParser()
print(chain.invoke({"q": "Say goodbye in Japanese."}))
