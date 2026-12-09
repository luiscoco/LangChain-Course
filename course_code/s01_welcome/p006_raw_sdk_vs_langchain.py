# Prompt #6 - The same task with a raw SDK and with LangChain
# Run prompt: "Tell me about Lisbon."

import anthropic
from langchain.chat_models import init_chat_model
from pydantic import BaseModel


class City(BaseModel):
    name: str
    country: str
    population: int


PROMPT = "Tell me about Lisbon."

# A) Raw SDK: you build the request, take the text out and parse it yourself.
client = anthropic.Anthropic()
response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=300,
    system="Reply ONLY with JSON: name, country, population (a number).",
    messages=[{"role": "user", "content": PROMPT}],
)
# Find the text block yourself: the reply can start with a "thinking" block.
text = next(b.text for b in response.content if b.type == "text")
# Strip the ```json fence the model often adds. Any other extra text fails.
text = text.strip().removeprefix("```json").removesuffix("```")
city_a = City.model_validate_json(text)
print("Raw SDK:  ", city_a)

# B) LangChain: describe the output once. The answer is already a City.
model = init_chat_model("anthropic:claude-haiku-5-5")
city_b = model.with_structured_output(City).invoke(PROMPT)
print("LangChain:", city_b)

# Switching provider is one string, e.g. "openai:<model-name>".
# With the raw SDK, it is a rewrite.
