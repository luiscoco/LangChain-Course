# Prompt #38 - Estimating the cost of a call
# Run prompt: "Summarize the history of Rome in 100 words."

from langchain.chat_models import init_chat_model

# Prices in US dollars per million tokens. Look up the current ones
# on your provider's pricing page: they differ per model and they change.
PRICE_IN = 0.10   # claude-haiku-5-5, December 2026
PRICE_OUT = 0.50


def cost(usage: dict) -> float:
    spent = usage["input_tokens"] * PRICE_IN + usage["output_tokens"] * PRICE_OUT
    return spent / 1_000_000


model = init_chat_model("anthropic:claude-haiku-5-5")
response = model.invoke("Summarize the history of Rome in 100 words.")

usage = response.usage_metadata
print(f"{usage['input_tokens']} tokens in, {usage['output_tokens']} tokens out")
print(f"This call:        ${cost(usage):.6f}")
print(f"1,000 like it:    ${cost(usage) * 1000:.2f}")
