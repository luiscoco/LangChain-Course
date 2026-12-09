# Prompt #244 - Capstone requirements as Pydantic models
# The capstone: the Lumen Books help desk. These models are its contract.

import os
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

DOCS = Path(__file__).resolve().parent.parent / "data" / "lumen"


class Settings(BaseModel):
    """Everything you may change without touching the code."""
    model: str = "anthropic:claude-haiku-5-5"
    embeddings: str = "ollama:nomic-embed-text"
    docs_dir: Path = DOCS
    max_refund_eur: float = Field(50.0, gt=0)  # above this: the manager decides
    model_call_limit: int = Field(8, ge=1)

    @classmethod
    def from_env(cls) -> "Settings":
        """LUMEN_MODEL, LUMEN_EMBEDDINGS, ... override the defaults."""
        names = {f"LUMEN_{name.upper()}": name for name in cls.model_fields}
        return cls(**{name: os.environ[env] for env, name in names.items()
                      if env in os.environ})


class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=64)
    message: str = Field(min_length=1, max_length=2000)


class Approval(BaseModel):
    """A tool call that waits for a member of staff."""
    tool: str
    args: dict


class ChatReply(BaseModel):
    answer: str | None = None  # None while a tool call waits for approval
    sources: list[str] = []
    waiting_for: Approval | None = None


class Decision(BaseModel):
    approve: bool
    note: str = ""  # tells the agent why, when you reject


if __name__ == "__main__":
    print(Settings.from_env())
    waiting = Approval(tool="refund_order", args={"order_id": "1042"})
    print(ChatReply(waiting_for=waiting).model_dump_json())
    try:
        ChatRequest(user_id="", message="Hi")
    except ValidationError as error:
        problem = error.errors()[0]
        print("rejected:", problem["loc"], problem["msg"])
