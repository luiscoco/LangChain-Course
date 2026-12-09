# Prompt #70 - Using the typed result in your code
# Run prompt: "Rate this product review: ..." (three reviews, in one batch)

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field


class Review(BaseModel):
    stars: int = Field(ge=1, le=5, description="1 = very bad, 5 = excellent")
    complaint: str | None = Field(default=None, description="The main complaint")


prompt = ChatPromptTemplate.from_template("Rate this product review: {review}")
model = init_chat_model("anthropic:claude-haiku-5-5")
rate = prompt | model.with_structured_output(Review)

reviews = [
    "Love it. Fast delivery and great sound.",
    "Works, but the battery lasts only 3 hours.",
    "Broke after one week. Never again.",
]
results = rate.batch([{"review": text} for text in reviews])

# Plain Python from here: no text to parse, just attributes with known types.
average = sum(review.stars for review in results) / len(results)
print(f"Average: {average:.1f} stars")
for review in results:
    if review.complaint:
        print(f"- {review.stars} stars: {review.complaint}")
