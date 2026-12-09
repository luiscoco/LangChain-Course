# Prompt #73 - Descriptions as instructions
# Run prompt: "Jazz night next Friday at 8 pm, tickets 45 dollars." (twice)

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

TEXT = "Jazz night next Friday at 8 pm, tickets 45 dollars."


class Event(BaseModel):
    date: str
    time: str
    price: float
    currency: str


class EventWithDescriptions(BaseModel):
    date: str = Field(description="ISO date YYYY-MM-DD. Today is 2026-12-04.")
    time: str = Field(description="24-hour time HH:MM")
    price: float = Field(description="Price as a number, without currency")
    currency: str = Field(description="ISO 4217 code, such as EUR or USD")


model = init_chat_model("anthropic:claude-haiku-5-5")
for schema in [Event, EventWithDescriptions]:
    print(model.with_structured_output(schema).invoke(TEXT))
