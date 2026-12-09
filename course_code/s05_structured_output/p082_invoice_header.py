# Prompt #82 - Project: extracting invoice header data
# Run prompt: "Extract the header of this invoice: ..." (invoice.txt)

from datetime import date, timedelta
from pathlib import Path

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

INVOICE = (Path(__file__).parent / "invoice.txt").read_text(encoding="utf-8")


class InvoiceHeader(BaseModel):
    number: str
    issue_date: date  # Pydantic turns "2026-11-28" into a real date
    seller: str = Field(description="Company name only, no address")
    buyer: str = Field(description="Company name only, no address")
    currency: str = Field(description="ISO 4217 code, such as EUR")


model = init_chat_model("anthropic:claude-haiku-5-5")
extract = model.with_structured_output(InvoiceHeader)

header = extract.invoke(f"Extract the header of this invoice:\n{INVOICE}")
print(header.model_dump_json(indent=2))

# Typed values are ready for real work, such as date maths:
due = header.issue_date + timedelta(days=30)
print("Payment due:", due.strftime("%d %B %Y"))
