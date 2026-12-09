# Prompt #75 - Extracting a list of items
# Run prompt: "List every person mentioned in this article: ..."

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

ARTICLE = """The new library opened on Monday. Mayor Elena Vidal cut the
ribbon, and architect Tomás Reyes explained the solar roof. Head librarian
Grace Okafor said the first 500 visitors got a free book bag. Local author
Sam Lee read from his new novel while children painted the walls outside."""


class Person(BaseModel):
    name: str
    role: str = Field(description="Their job or role, as the article says")


class People(BaseModel):
    """Every person mentioned in the text, in order of appearance."""

    people: list[Person]  # the list goes INSIDE one object


model = init_chat_model("anthropic:claude-haiku-5-5")
extract = model.with_structured_output(People)

result = extract.invoke(f"List every person mentioned in this text:\n{ARTICLE}")
print(f"{len(result.people)} people found")
for person in result.people:
    print(f"- {person.name:<14} {person.role}")
