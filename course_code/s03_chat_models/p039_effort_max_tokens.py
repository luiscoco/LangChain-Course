# Prompt #39 - reasoning_effort and max_tokens
# Run prompts: the bat-and-ball puzzle at low and high effort, and "Explain photosynthesis."

from langchain.chat_models import init_chat_model

question = ("A bat and a ball cost 1.10 euros. The bat costs 1.00 euro more "
            "than the ball. How much is the ball? Answer with the number only.")

# reasoning_effort: how much the model thinks before it answers.
# Current Claude models reject temperature: effort is the dial to turn.
for effort in ("low", "high"):
    model = init_chat_model("anthropic:claude-haiku-5-5",
                            reasoning_effort=effort)
    response = model.invoke(question)
    tokens = response.usage_metadata["output_tokens"]  # thinking included
    print(f"effort={effort:<4} answer={response.text!r:8} {tokens} output tokens")

# max_tokens: a hard limit on the length of the answer
short = init_chat_model("anthropic:claude-haiku-5-5", max_tokens=40,
                        reasoning_effort="low")
response = short.invoke("Explain photosynthesis.")
print(response.text)
print("stop_reason:", response.response_metadata["stop_reason"])
