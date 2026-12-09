# Prompt #77 - function_calling, json_schema and json_mode
# Run prompt: "Name a famous painting by Frida Kahlo." (once per method)

from langchain.chat_models import init_chat_model
from pydantic import BaseModel


class Painting(BaseModel):
    title: str
    year: int


model = init_chat_model("anthropic:claude-haiku-5-5")
question = "Name a famous painting by Frida Kahlo."

# function_calling: the schema is sent as a tool; the answer is a tool call.
# json_schema: the provider's structured-output feature; the answer is JSON text.
for method in ["function_calling", "json_schema"]:
    structured = model.with_structured_output(
        Painting, method=method, include_raw=True)
    result = structured.invoke(question)
    raw = result["raw"]
    print(f"{method:<17} -> {result['parsed']}")
    print(f"{'':<20} tool calls: {len(raw.tool_calls)} | text: {raw.text[:40]}")
