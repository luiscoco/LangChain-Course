# Prompt #18 - Validation and ValidationError
# Run prompt: "Who wrote One Hundred Years of Solitude, and when?"

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, ValidationError


class Book(BaseModel):
    title: str
    author: str
    year: int


try:
    Book(title="Don Quixote", year="sixteen-oh-five")  # no author, bad year
except ValidationError as error:
    print(error.error_count(), "problems found:")
    for problem in error.errors():
        print(" -", problem["loc"][0], "->", problem["msg"])

# A model's answer goes through the same check: bad data never gets past it.
model = init_chat_model("anthropic:claude-haiku-5-5")
reader = model.with_structured_output(Book)
book = reader.invoke("Who wrote One Hundred Years of Solitude, and when?")
print("Validated:", book)
