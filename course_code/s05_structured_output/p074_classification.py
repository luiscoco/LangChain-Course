# Prompt #74 - Literal labels for classification
# Run prompt: four customer messages, each classified

from typing import Literal

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field


class Triage(BaseModel):
    """How to handle one customer message."""

    category: Literal["billing", "bug", "feature_request", "other"]
    urgency: Literal["low", "medium", "high"]
    confidence: float = Field(ge=0, le=1, description="How sure you are, 0 to 1")


model = init_chat_model("anthropic:claude-haiku-5-5")
triage = model.with_structured_output(Triage)

messages = [
    "I was charged twice this month!",
    "The export button does nothing on Safari.",
    "Could you add a dark mode?",
    "Hi, quick question about my account.",
]
for text, result in zip(messages, triage.batch(messages)):
    flag = "  <- check by hand" if result.confidence < 0.7 else ""
    print(f"{text[:24]:<26}{result.category:<16}{result.urgency:<7}"
          f"{result.confidence:.2f}{flag}")
