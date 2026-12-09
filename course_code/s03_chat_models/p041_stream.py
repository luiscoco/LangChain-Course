# Prompt #41 - stream()
# Run prompt: "Write a haiku about Python."

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")

chunks = 0
for chunk in model.stream("Write a haiku about Python."):
    print(chunk.text, end="", flush=True)  # print each piece as it arrives
    chunks += 1

print(f"\n({chunks} chunks)")
