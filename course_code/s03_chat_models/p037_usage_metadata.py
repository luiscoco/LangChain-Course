# Prompt #37 - usage_metadata
# Run prompts: "Hi!" and "Write a four-line poem about the sea."

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")

for prompt in ["Hi!", "Write a four-line poem about the sea."]:
    usage = model.invoke(prompt).usage_metadata
    print(f"{prompt:<40} in={usage['input_tokens']:<4} "
          f"out={usage['output_tokens']:<4} total={usage['total_tokens']}")
