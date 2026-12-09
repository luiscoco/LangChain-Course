# Prompt #87 - The tool schema from type hints and docstring
# Run prompt: "How much is it to send a 2.5 kg parcel by express?"

import json

from langchain.chat_models import init_chat_model
from langchain.tools import tool


@tool(parse_docstring=True)  # read the "Args:" section for parameter descriptions
def shipping_cost(weight_kg: float, express: bool = False) -> float:
    """Calculate the shipping cost of a parcel in euros.

    Args:
        weight_kg: The weight of the parcel in kilograms.
        express: True for next-day delivery.
    """
    price = 4.0 + 1.5 * weight_kg
    return round(price * 2 if express else price, 2)


# This is what the model receives: name, description and a JSON Schema.
schema = shipping_cost.tool_call_schema.model_json_schema()
print(shipping_cost.name, "-", shipping_cost.description)
print(json.dumps(schema["properties"], indent=2))
print("required:", schema["required"])

# The model fills the schema: a float for the weight, a bool for express.
model = init_chat_model("anthropic:claude-haiku-5-5").bind_tools([shipping_cost])
reply = model.invoke("How much is it to send a 2.5 kg parcel by express?")
args = reply.tool_calls[0]["args"]
print("model asks:", args, "->", shipping_cost.invoke(args), "EUR")
