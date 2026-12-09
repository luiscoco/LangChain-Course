# Prompt #71 - A TypedDict and a JSON Schema as the output
# Run prompt: "Tell me about Paris." (once per schema)

from typing import Annotated, TypedDict

from langchain.chat_models import init_chat_model


class Capital(TypedDict):
    """Facts about a capital city."""

    city: str
    # Annotated[type, default, description]: ... means "required"
    country: Annotated[str, ..., "The country it is the capital of"]
    population: Annotated[int, ..., "Approximate population"]


# The same shape, written as a JSON Schema dictionary:
capital_schema = {
    "title": "Capital",
    "description": "Facts about a capital city.",
    "type": "object",
    "properties": {
        "city": {"type": "string"},
        "country": {"type": "string"},
        "population": {"type": "integer"},
    },
    "required": ["city", "country", "population"],
}

model = init_chat_model("anthropic:claude-haiku-5-5")
for schema in [Capital, capital_schema]:
    result = model.with_structured_output(schema).invoke("Tell me about Paris.")
    print(type(result).__name__, result)  # a plain dict, not validated
