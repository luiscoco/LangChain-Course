# Prompt #33 - Switching provider with one string
# Run prompt: "Explain recursion in one sentence." on two models

from langchain.chat_models import init_chat_model

question = "Explain recursion in one sentence."

for name in ["anthropic:claude-sonnet-5-5", "anthropic:claude-haiku-5-5"]:
    model = init_chat_model(name)  # the only line that changes
    response = model.invoke(question)
    tokens = response.usage_metadata["total_tokens"]
    print(f"{name}  ({tokens} tokens)\n  {response.text}")

# Another provider needs only its package and its API key, for example:
#   pip install langchain-openai   ->   init_chat_model("openai:<model-name>")
