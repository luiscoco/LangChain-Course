# Prompt #83 - Project: extracting invoice line items
# Run prompt: "Extract this invoice: ..." (invoice.txt)

from datetime import date
from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

INVOICE = (Path(__file__).parent / "invoice.txt").read_text(encoding="utf-8")


class LineItem(BaseModel):
    description: str
    quantity: float
    unit_price: float
    amount: float = Field(description="The line amount, as printed")


class Invoice(BaseModel):
    number: str
    issue_date: date
    currency: str = Field(description="ISO 4217 code, such as EUR")
    items: list[LineItem]
    subtotal: float
    tax_rate: float = Field(description="As a fraction: 0.21 for 21%")
    tax: float
    total: float


prompt = ChatPromptTemplate.from_messages([
    ("system", "Extract invoice data. Copy every number exactly as printed, "
               "even if it looks wrong. Never correct or compute numbers."),
    ("human", "{invoice}"),
])
model = init_chat_model("anthropic:claude-haiku-5-5")
extract = prompt | model.with_structured_output(Invoice)

invoice = extract.invoke({"invoice": INVOICE})
print(f"{invoice.number}  {invoice.issue_date}  ({len(invoice.items)} lines)")
for item in invoice.items:
    print(f"{item.description:<14}{item.quantity:>5g} x {item.unit_price:>6.2f}"
          f"{item.amount:>9.2f}")
print(f"{'Total':<29}{invoice.total:>9.2f} {invoice.currency}")
