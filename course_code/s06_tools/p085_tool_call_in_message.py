# Prompt #85 - A tool call inside an AIMessage
# Run prompts: "What's the weather in Oslo?" and "Write a haiku about rain."

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field


class GetWeather(BaseModel):
    """Get the current weather in a city."""

    city: str = Field(description="The city name, such as Paris")


model = init_chat_model("anthropic:claude-haiku-5-5")
model_with_tools = model.bind_tools([GetWeather])  # the model now KNOWS the tool

for question in ["What's the weather in Oslo?", "Write a haiku about rain."]:
    response = model_with_tools.invoke(question)
    print(f"Q: {question}")
    print("   text:      ", repr(response.text[:50]))
    for call in response.tool_calls:  # a list of dicts: name, args, id
        print("   tool call: ", call["name"], call["args"], call["id"])
