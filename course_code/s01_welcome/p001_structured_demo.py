# Prompt #1 - Demo: a model that answers with structured data
# Run prompt: "Tell me about Madrid."

from langchain.chat_models import init_chat_model
from pydantic import BaseModel


# 1. Describe the shape of the answer you want.
class City(BaseModel):
    name: str
    country: str
    population: int
    famous_for: list[str]


# 2. Pick a model and ask it to answer with that shape.
model = init_chat_model("anthropic:claude-haiku-5-5")
structured_model = model.with_structured_output(City)

# 3. Run it.
city = structured_model.invoke("Tell me about Madrid.")  # a City object, not text

print(city)
print(f"{city.name} has {city.population:,} people.")
print("Top sight:", city.famous_for[0])
