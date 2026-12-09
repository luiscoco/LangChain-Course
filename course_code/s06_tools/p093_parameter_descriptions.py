# Prompt #93 - Parameter descriptions
# Run prompt: "It's 72 degrees in Miami. What is that in Celsius?"

from typing import Annotated, Literal

from langchain.chat_models import init_chat_model
from langchain.tools import tool


@tool
def convert_temperature(
    value: Annotated[float, "The temperature to convert"],
    from_unit: Annotated[Literal["C", "F"], "The unit of value, NOT the target"],
) -> float:
    """Convert a temperature between Celsius and Fahrenheit."""
    if from_unit == "F":
        return round((value - 32) * 5 / 9, 1)
    return round(value * 9 / 5 + 32, 1)


for name, field in convert_temperature.args.items():
    print(f"{name:<10} {field['type']:<7} {field['description']}",
          field.get("enum", ""))

model = init_chat_model("anthropic:claude-haiku-5-5")
response = model.bind_tools([convert_temperature]).invoke(
    "It's 72 degrees in Miami. What is that in Celsius?")
call = response.tool_calls[0]
print("args:  ", call["args"])
print("result:", convert_temperature.invoke(call["args"]))
