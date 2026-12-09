# Prompt #69 - A Pydantic model as the output
# Run prompt: "Give me a simple recipe for pancakes."

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field


class Recipe(BaseModel):
    """A short cooking recipe."""

    name: str
    servings: int
    minutes: int = Field(description="Total time to make it, in minutes")
    ingredients: list[str]
    steps: list[str]


model = init_chat_model("anthropic:claude-haiku-5-5")
recipe_model = model.with_structured_output(Recipe)

recipe = recipe_model.invoke("Give me a simple recipe for pancakes.")

print(type(recipe))  # a real Recipe object, already validated
print(f"{recipe.name}: {recipe.servings} servings, {recipe.minutes} min")
print("You need:", ", ".join(recipe.ingredients))
for number, step in enumerate(recipe.steps, start=1):
    print(f"{number}. {step}")
