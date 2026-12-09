# Prompt #24 - model_dump and model_validate
# Run prompt: "Tell me about Valencia."

from langchain.chat_models import init_chat_model
from pydantic import BaseModel


class City(BaseModel):
    name: str
    country: str
    population: int


city = City(name="Madrid", country="Spain", population=3_400_000)

# Model -> dict and JSON text (to save, send or log it)
print(city.model_dump())
print(city.model_dump_json())

# dict and JSON text -> model (validated on the way in)
data = {"name": "Lisbon", "country": "Portugal", "population": "545000"}
print(City.model_validate(data))
text = '{"name": "Rome", "country": "Italy", "population": 2800000}'
print(City.model_validate_json(text))

# A model's answer is a City too, so you can save it as JSON the same way:
model = init_chat_model("anthropic:claude-haiku-5-5")
answer = model.with_structured_output(City).invoke("Tell me about Valencia.")
print(answer.model_dump_json())
