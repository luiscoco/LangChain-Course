# Prompt #27 - Iterating over a stream
# Run prompt: "In one short sentence: why is the sky blue?"

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")

# stream() is a generator: each chunk is a small piece of the answer.
full = None
for chunk in model.stream("In one short sentence: why is the sky blue?"):
    print(repr(chunk.text), end=" ")
    full = chunk if full is None else full + chunk  # chunks add up

print()
print("Full answer:", full.text)
