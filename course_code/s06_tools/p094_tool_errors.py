# Prompt #94 - Returning errors to the model
# Run prompt: "How many blue mugs do we have in stock?"

from langchain.chat_models import init_chat_model
from langchain.tools import ToolException, tool

STOCK = {"mug-blue": 14, "mug-white": 0, "tshirt-m": 31}


@tool
def get_stock(product_id: str) -> int:
    """Get the number of units in stock for one product id.

    If you are not sure of the id, call it with the product name:
    the error lists the valid ids.
    """
    if product_id not in STOCK:
        # The message is for the model: say what is wrong and how to fix it.
        raise ToolException(f"Unknown product id {product_id!r}. "
                            f"Valid ids: {', '.join(STOCK)}")
    return STOCK[product_id]


get_stock.handle_tool_error = True  # send the error to the model, don't crash

model = init_chat_model("anthropic:claude-haiku-5-5")
model_with_tools = model.bind_tools([get_stock])

messages = [("human", "How many blue mugs do we have in stock?")]
while True:
    ai_message = model_with_tools.invoke(messages)
    messages.append(ai_message)
    if not ai_message.tool_calls:
        break
    for call in ai_message.tool_calls:
        result = get_stock.invoke(call)
        print(f"{call['args']} -> {result.status}")
        print("   ", result.content)
        messages.append(result)

print("answer:", ai_message.text)
