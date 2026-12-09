# Prompt #100 - Project: one model with both tools
# Run prompt: "I'm in Tokyo tomorrow with 500 euros. Weather, and how many yen?"
# Run it from any folder: Python finds the two tool files next to this one.

from langchain.chat_models import init_chat_model

from p098_weather_tool import get_weather
from p099_currency_tool import convert_currency

SYSTEM = ("You are a travel assistant. Use the tools for weather and money; "
          "never guess numbers. Answer in at most 3 short sentences.")

tools = {t.name: t for t in [get_weather, convert_currency]}
model = init_chat_model("anthropic:claude-haiku-5-5")
model = model.bind_tools(list(tools.values()))


def ask(question: str) -> str:
    messages = [("system", SYSTEM), ("human", question)]
    for _ in range(5):  # a safety limit on the number of rounds
        ai_message = model.invoke(messages)
        messages.append(ai_message)
        if not ai_message.tool_calls:
            return ai_message.text
        for call in ai_message.tool_calls:  # often 2 calls in one message
            result = tools[call["name"]].invoke(call)
            print(f"  [{call['name']}] {result.content}")
            messages.append(result)
    return "Sorry, I could not finish."


print(ask("I'm in Tokyo tomorrow with 500 euros. Weather, and how many yen?"))
