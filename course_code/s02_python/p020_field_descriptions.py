# Prompt #20 - Field descriptions the model can read
# Run prompt: "I loved the film where Neo takes the red pill."

import json

from langchain.chat_models import init_chat_model
from langchain_core.utils.function_calling import convert_to_openai_tool
from pydantic import BaseModel, Field


class Movie(BaseModel):
    """A movie the user mentioned."""

    title: str = Field(description="The original title of the movie")
    year: int = Field(description="Year of release, e.g. 1994")


# This is the tool definition the model receives for structured output.
definition = convert_to_openai_tool(Movie)
print(json.dumps(definition["function"], indent=2))

# Now send it for real: the descriptions guide the model's answer.
model = init_chat_model("anthropic:claude-haiku-5-5")
reader = model.with_structured_output(Movie)
print(reader.invoke("I loved the film where Neo takes the red pill."))
