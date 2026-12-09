# Prompt #72 - include_raw for debugging
# Run prompt: "Tell me about Rome."

from langchain.chat_models import init_chat_model
from pydantic import BaseModel


class Capital(BaseModel):
    city: str
    country: str
    population: int


model = init_chat_model("anthropic:claude-haiku-5-5")
structured = model.with_structured_output(Capital, include_raw=True)

result = structured.invoke("Tell me about Rome.")
print(list(result))  # three keys instead of one object
print("parsed:", result["parsed"])
print("error: ", result["parsing_error"])  # None, or the error: it is not raised

raw = result["raw"]  # the AIMessage the model really sent
call = raw.tool_calls[0]
print("tool call:", call["name"], call["args"])
print("tokens:", raw.usage_metadata["total_tokens"])
