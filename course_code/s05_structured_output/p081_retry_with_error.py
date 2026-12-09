# Prompt #81 - Retrying with the error message
# Run prompt: "Write 3 slogans for a bike shop." (validator: 5 words or fewer)

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field, field_validator


class Slogans(BaseModel):
    slogans: list[str] = Field(description="Exactly 3 slogans")

    @field_validator("slogans")
    @classmethod
    def short(cls, value: list[str]) -> list[str]:
        for slogan in value:
            if len(slogan.split()) > 5:
                raise ValueError(f"over 5 words: {slogan!r}")
        return value


model = init_chat_model("anthropic:claude-haiku-5-5")
structured = model.with_structured_output(Slogans, include_raw=True)

messages = [("human", "Write 3 slogans for a bike shop.")]
for attempt in range(1, 4):
    result = structured.invoke(messages)
    error = result["parsing_error"]
    if error is None:
        break
    reason = error.errors()[0]["msg"]
    print(f"attempt {attempt} failed: {reason}")
    # Send the error back: the model reads it and fixes its answer.
    messages.append(("human", f"Your answer failed validation: {reason}. "
                              "Try again."))
else:
    raise RuntimeError("still invalid after 3 attempts")

for slogan in result["parsed"].slogans:
    print("-", slogan)
