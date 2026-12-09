# Prompt #23 - model_json_schema
# Run prompt: "Tell me about Porto."

import json

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field


class City(BaseModel):
    name: str
    country: str
    population: int = Field(gt=0, description="Number of people living there")


# JSON Schema: the standard way to describe the shape of JSON data.
print(json.dumps(City.model_json_schema(), indent=2))

# LangChain sends this schema to the model, and the answer follows it:
model = init_chat_model("anthropic:claude-haiku-5-5")
print(model.with_structured_output(City).invoke("Tell me about Porto."))
