# Prompt #59 - RunnableLambda
# Run prompt: "Describe a rainbow in one sentence."

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda


# Any Python function with one input can be a step in a chain.
def add_stats(text: str) -> dict:
    return {"text": text, "words": len(text.split()), "chars": len(text)}


model = init_chat_model("anthropic:claude-haiku-5-5")
prompt = ChatPromptTemplate.from_template("Describe {thing} in one sentence.")

chain = prompt | model | StrOutputParser() | RunnableLambda(add_stats)
# After a |, a plain function works too:  ... | StrOutputParser() | add_stats

result = chain.invoke({"thing": "a rainbow"})
print(result["text"])
print(f"{result['words']} words, {result['chars']} characters")
