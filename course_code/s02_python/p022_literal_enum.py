# Prompt #22 - Literal and Enum choices
# Run prompt: "The battery died after two days. Very disappointed."

from enum import Enum
from typing import Literal

from langchain.chat_models import init_chat_model
from pydantic import BaseModel


class Department(str, Enum):
    SALES = "sales"
    SUPPORT = "support"
    BILLING = "billing"


class Ticket(BaseModel):
    sentiment: Literal["positive", "negative", "neutral"]  # one of these texts
    department: Department  # one of the Enum values


model = init_chat_model("anthropic:claude-haiku-5-5")
classify = model.with_structured_output(Ticket)

ticket = classify.invoke("The battery died after two days. Very disappointed.")

print(ticket)
if ticket.department is Department.SUPPORT:
    print("Send to the support team.")
