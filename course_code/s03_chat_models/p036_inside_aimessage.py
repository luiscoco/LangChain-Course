# Prompt #36 - text, content_blocks and metadata
# Run prompt: "Say hello in French."

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")
response = model.invoke("Say hello in French.")

print("text:          ", response.text)            # just the words
print("content_blocks:", response.content_blocks)  # typed pieces of the answer
print("id:            ", response.id)
print("model_name:    ", response.response_metadata["model_name"])
print("stop_reason:   ", response.response_metadata["stop_reason"])
print("usage_metadata:", response.usage_metadata)
