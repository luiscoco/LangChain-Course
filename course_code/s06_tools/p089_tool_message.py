# Prompt #89 - Running the tool and sending a ToolMessage
# Run prompt: "What is 37 times 41, plus 15% tip?"

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage
from langchain.tools import tool


@tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


tools = {"multiply": multiply}
model = init_chat_model("anthropic:claude-haiku-5-5")
model_with_tools = model.bind_tools(list(tools.values()))

messages = [HumanMessage("What is 37 times 41, plus 15% tip?")]

# The tool-calling loop: ask, run the tools it wants, send the results, repeat.
while True:
    ai_message = model_with_tools.invoke(messages)
    messages.append(ai_message)
    if not ai_message.tool_calls:
        break  # no more tools wanted: this is the final answer
    for call in ai_message.tool_calls:
        tool_message = tools[call["name"]].invoke(call)  # returns a ToolMessage
        print(f"tool: {call['name']}({call['args']}) -> {tool_message.content}")
        messages.append(tool_message)

print("answer:", ai_message.text)
print(" > ".join(type(m).__name__.removesuffix("Message") for m in messages))
