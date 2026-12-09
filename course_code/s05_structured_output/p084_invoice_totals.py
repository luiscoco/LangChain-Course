# Prompt #84 - Project: validating invoice totals
# Run prompt: "Extract this invoice: ..." (invoice.txt, then invoice_bad.txt)

from datetime import date
from math import isclose
from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

FOLDER = Path(__file__).parent


class LineItem(BaseModel):  # the same models as Prompt #83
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


def check_totals(invoice: Invoice) -> list[str]:
    """Plain Python: the maths the model must never be trusted with."""
    problems = []
    for item in invoice.items:
        expected = item.quantity * item.unit_price
        if not isclose(expected, item.amount, abs_tol=0.01):
            problems.append(f"{item.description}: {item.quantity:g} x "
                            f"{item.unit_price:.2f} is {expected:.2f}, "
                            f"not {item.amount:.2f}")
    if not isclose(sum(i.amount for i in invoice.items), invoice.subtotal,
                   abs_tol=0.01):
        problems.append("the lines do not add up to the subtotal")
    tax = invoice.subtotal * invoice.tax_rate
    if not isclose(tax, invoice.tax, abs_tol=0.01):
        problems.append("the tax does not match the tax rate")
    if not isclose(invoice.subtotal + invoice.tax, invoice.total, abs_tol=0.01):
        problems.append("subtotal + tax is not the total")
    return problems


prompt = ChatPromptTemplate.from_messages([
    ("system", "Extract invoice data. Copy every number exactly as printed, "
               "even if it looks wrong. Never correct or compute numbers."),
    ("human", "{invoice}"),
])
model = init_chat_model("anthropic:claude-haiku-5-5")
extract = prompt | model.with_structured_output(Invoice)

for name in ["invoice.txt", "invoice_bad.txt"]:
    text = (FOLDER / name).read_text(encoding="utf-8")
    invoice = extract.invoke({"invoice": text})
    problems = check_totals(invoice)
    print(f"{invoice.number}: {'NEEDS REVIEW' if problems else 'OK'}"
          f"  ({invoice.total:.2f} {invoice.currency})")
    for problem in problems:
        print("  -", problem)
