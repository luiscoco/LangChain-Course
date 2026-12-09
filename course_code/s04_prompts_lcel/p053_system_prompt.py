# Prompt #53 - Role, task, rules and format
# Run prompt: the same code review with a vague and a structured system prompt

from langchain.chat_models import init_chat_model

BEFORE = "You are helpful. Help with code."

AFTER = """\
Role: You are a senior Python reviewer who teaches beginners.
Task: Review the code the user sends.
Rules:
- Point out at most 2 problems, the most important first.
- Never rewrite the whole program.
Format:
Problem: <one sentence>
Fix: <one line of code>"""

code = "def average(xs): return sum(xs) / len(xs)"

model = init_chat_model("anthropic:claude-haiku-5-5")
for name, system in [("BEFORE", BEFORE), ("AFTER", AFTER)]:
    response = model.invoke([("system", system), ("human", code)])
    tokens = response.usage_metadata["output_tokens"]
    print(f"--- {name} ({tokens} tokens)\n{response.text}\n")
