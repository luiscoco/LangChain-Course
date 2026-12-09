# Prompt #16 - Annotated: adding notes to a type
# Run prompt: "What will the weather be in Seville for the next 3 days?"

from typing import Annotated

from langchain.chat_models import init_chat_model
from langchain.tools import tool


@tool
def get_weather(
    city: Annotated[str, "City name, for example Madrid"],
    days: int = 1,
) -> str:
    """Get the weather forecast for a city."""
    return f"Sunny in {city} for {days} day(s)"


# The note in Annotated becomes the description the model will read.
print(get_weather.name, "->", get_weather.description)
for name, schema in get_weather.args.items():
    print(f"  {name}: {schema['type']:<8} {schema.get('description', '')}")

# A tool is still something you can run yourself:
print(get_weather.invoke({"city": "Madrid", "days": 2}))

# The model reads those notes and fills in both arguments:
model = init_chat_model("anthropic:claude-haiku-5-5").bind_tools([get_weather])
reply = model.invoke("What will the weather be in Seville for the next 3 days?")
call = reply.tool_calls[0]
print("Model call:", call["args"], "->", get_weather.invoke(call["args"]))
