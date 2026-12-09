# Prompt #17 - Defining a BaseModel
# Run prompt: "The novel about a knight and his squire Sancho Panza"

from langchain.chat_models import init_chat_model
from pydantic import BaseModel


class Book(BaseModel):
    title: str
    author: str
    year: int


book = Book(title="Don Quixote", author="Miguel de Cervantes", year=1605)

print(book)
print(book.title, "-", book.year)

# Pydantic converts when it safely can: the text "1605" becomes the int 1605.
same_book = Book(title="Don Quixote", author="Cervantes", year="1605")
print(type(same_book.year))

# The same class tells a real model what to give back (Section 5):
model = init_chat_model("anthropic:claude-haiku-5-5")
reader = model.with_structured_output(Book)
found = reader.invoke("The novel about a knight and his squire Sancho Panza")
print(type(found).__name__, "->", found)
