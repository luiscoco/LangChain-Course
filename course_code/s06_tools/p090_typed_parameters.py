# Prompt #90 - Typed parameters
# Run prompt: "Book a table at Casa Lola for 4 people on 2026-12-12, outside."

from typing import Literal

from langchain.chat_models import init_chat_model
from langchain.tools import tool


@tool
def book_table(restaurant: str, people: int, date: str,
               time: str = "20:00",
               area: Literal["inside", "outside"] = "inside") -> str:
    """Book a restaurant table. date is YYYY-MM-DD, time is HH:MM."""
    return f"Booked {restaurant}: {people} people, {date} {time}, {area}."


# Types, defaults and choices, all read from the type hints:
for name, field in book_table.args.items():
    print(f"{name:<11}{field['type']:<8}{field.get('default', 'required')!s:<9}"
          f"{field.get('enum', '')}")

model = init_chat_model("anthropic:claude-haiku-5-5")
model_with_tools = model.bind_tools([book_table])
response = model_with_tools.invoke(
    "Book a table at Casa Lola for 4 people on 2026-12-12, outside.")

call = response.tool_calls[0]
for key, value in call["args"].items():  # people is an int; no time given
    print(f"  {key} = {value!r}")
print(book_table.invoke(call["args"]))
