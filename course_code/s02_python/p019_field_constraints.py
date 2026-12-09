# Prompt #19 - Field() with defaults and constraints
# Run prompt: "Review: great keyboard, keys feel nice, but a bit loud."

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field, ValidationError


class Review(BaseModel):
    product: str = Field(max_length=30)  # at most 30 characters
    rating: int = Field(ge=1, le=5)      # from 1 to 5
    tags: list[str] = []                 # optional: empty list by default


print(Review(product="Keyboard", rating=5))

try:
    Review(product="Keyboard", rating=9)
except ValidationError as error:
    print(error.errors()[0]["msg"])

# The limits travel to the model too: it must give a rating from 1 to 5.
model = init_chat_model("anthropic:claude-haiku-5-5")
reader = model.with_structured_output(Review)
print(reader.invoke("Review: great keyboard, keys feel nice, but a bit loud."))
