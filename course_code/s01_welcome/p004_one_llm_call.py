# Prompt #4 - What one LLM call is: messages in, a message out
# Run prompt: "Complete the sentence: The sky is"

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")

response = model.invoke("Complete the sentence: The sky is")

print("Answer:", response.text)
# The model always answers with a message.
print("Type:  ", type(response).__name__)

# The message also says how many tokens went in and came out.
usage = response.usage_metadata
print("Tokens:", usage["input_tokens"], "in,", usage["output_tokens"], "out")
