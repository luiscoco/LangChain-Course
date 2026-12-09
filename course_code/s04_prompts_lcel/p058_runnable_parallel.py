# Prompt #58 - RunnableParallel
# Run prompts: a one-line joke and a two-line poem about cats, at the same time

import time

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel

model = init_chat_model("anthropic:claude-haiku-5-5")
parser = StrOutputParser()

joke = ChatPromptTemplate.from_template("Tell a one-line joke about {topic}.")
poem = ChatPromptTemplate.from_template("Write a two-line poem about {topic}.")

# Both branches get the same input and run at the same time.
both = RunnableParallel(joke=joke | model | parser, poem=poem | model | parser)

start = time.perf_counter()
result = both.invoke({"topic": "cats"})
print("JOKE:", result["joke"])
print("POEM:", result["poem"])
print(f"Both in {time.perf_counter() - start:.1f} s")
