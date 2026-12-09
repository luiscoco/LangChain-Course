# Prompt #56 - The Runnable interface
# Run prompts: "Give me a title for a story about the moon / Mars / Venus / the sun."

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable

prompt = ChatPromptTemplate.from_template(
    "Give me a title for a story about {topic}. Title only.")
model = init_chat_model("anthropic:claude-haiku-5-5")
parser = StrOutputParser()
chain = prompt | model | parser

# Every piece, and the chain itself, is a Runnable...
for part in (prompt, model, parser, chain):
    print(f"{type(part).__name__:<20} Runnable: {isinstance(part, Runnable)}")

# ...so every piece has the same methods:
print(chain.invoke({"topic": "the moon"}))
print(chain.batch([{"topic": "Mars"}, {"topic": "Venus"}]))
for piece in chain.stream({"topic": "the sun"}):
    print(piece, end="|")
print()
