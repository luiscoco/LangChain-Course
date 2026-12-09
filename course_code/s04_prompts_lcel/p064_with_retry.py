# Prompt #64 - with_retry
# Run prompt: "Write a one-line motto for a bakery." - then a flaky "save" step

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda

attempts = 0


def save(text: str) -> str:
    """Pretend to save to a database that fails twice, then works."""
    global attempts
    attempts += 1
    print(f"  save attempt {attempts}")
    if attempts < 3:
        raise ConnectionError("database busy")
    return f"saved: {text}"


flaky_save = RunnableLambda(save).with_retry(
    stop_after_attempt=3,                       # try at most 3 times
    retry_if_exception_type=(ConnectionError,),  # only for this error
)

model = init_chat_model("anthropic:claude-haiku-5-5")
chain = model | StrOutputParser() | flaky_save
print(chain.invoke("Write a one-line motto for a bakery."))
