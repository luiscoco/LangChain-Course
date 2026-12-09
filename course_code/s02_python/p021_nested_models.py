# Prompt #21 - Nested models and lists of models
# Run prompt: "2 coffees at 1.50 and 1 croissant at 2.20, for Ana."

from langchain.chat_models import init_chat_model
from pydantic import BaseModel


class Item(BaseModel):
    name: str
    quantity: int
    unit_price: float


class Order(BaseModel):
    customer: str
    items: list[Item]  # a list of other models


model = init_chat_model("anthropic:claude-haiku-5-5")
extract = model.with_structured_output(Order)

order = extract.invoke("2 coffees at 1.50 and 1 croissant at 2.20, for Ana.")

print("Customer:", order.customer)
total = 0.0
for item in order.items:
    line_total = item.quantity * item.unit_price
    total += line_total
    print(f"{item.quantity} x {item.name:<10} {line_total:.2f}")
print(f"Total: {total:.2f}")
