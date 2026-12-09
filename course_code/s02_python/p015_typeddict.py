# Prompt #15 - TypedDict for dictionaries with known keys
# Run prompt: "The first Matrix film"

from typing import TypedDict

from langchain.chat_models import init_chat_model


# A TypedDict describes a dict: which keys it has and the type of each value.
class Movie(TypedDict):
    """A movie."""

    title: str
    year: int


movie: Movie = {"title": "The Matrix", "year": 1999}

print(movie["title"], movie["year"])
print(type(movie))  # still a plain dict at run time
print(Movie.__annotations__)

# Like type hints, a TypedDict is not checked when the code runs.
# Your editor warns about "1979" (a str), but Python accepts it:
wrong: Movie = {"title": "Alien", "year": "1979"}
print(wrong)

# The model can fill a TypedDict for you (more in Section 5):
model = init_chat_model("anthropic:claude-haiku-5-5")
print(model.with_structured_output(Movie).invoke("The first Matrix film"))
