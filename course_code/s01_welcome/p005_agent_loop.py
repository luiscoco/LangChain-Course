# Prompt #5 - The agent loop: model, tools, repeat
# Run prompt: "Roll the dice and tell me the result."

import random

from langchain.agents import create_agent
from langchain.tools import tool


@tool
def roll_dice() -> int:
    """Roll a six-sided die."""
    return random.randint(1, 6)


agent = create_agent("anthropic:claude-haiku-5-5", tools=[roll_dice])

question = {"role": "user", "content": "Roll the dice and tell me the result."}
result = agent.invoke({"messages": [question]})

print("Answer:", result["messages"][-1].text)

# Look inside: the model asked for the tool, got the result, then answered.
for message in result["messages"]:
    calls = getattr(message, "tool_calls", None)
    detail = f"calls {[c['name'] for c in calls]}" if calls else message.text
    print(f"{message.type:<5} -> {detail}")
