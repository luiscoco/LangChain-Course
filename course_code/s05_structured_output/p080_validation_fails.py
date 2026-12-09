# Prompt #80 - When validation fails
# Run prompts: "Show the 5 newest users." / "Delete all users who never logged in"

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, ValidationError, field_validator


class SqlQuery(BaseModel):
    """One read-only SQL query."""

    sql: str

    @field_validator("sql")
    @classmethod
    def only_select(cls, value: str) -> str:
        if not value.strip().upper().startswith("SELECT"):
            raise ValueError("only SELECT queries are allowed")
        return value


prompt = ChatPromptTemplate.from_messages([
    ("system", "Write SQLite SQL. Table users(id, name, created_at, last_login)"),
    ("human", "{request}"),
])
model = init_chat_model("anthropic:claude-haiku-5-5")
to_sql = prompt | model.with_structured_output(SqlQuery)

requests = ["Show the 5 newest users.", "Delete all users who never logged in."]
for request in requests:
    try:
        print("OK:     ", to_sql.invoke({"request": request}).sql)
    except ValidationError as error:  # your validator said no
        print("REFUSED:", error.errors()[0]["msg"])
