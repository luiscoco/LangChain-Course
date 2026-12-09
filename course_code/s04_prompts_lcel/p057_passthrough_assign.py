# Prompt #57 - RunnablePassthrough and assign
# Run prompt: "Summarize in at most 10 words:" + a short text about LangChain

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

model = init_chat_model("anthropic:claude-haiku-5-5")
prompt = ChatPromptTemplate.from_template("Summarize in at most 10 words: {text}")
summarize = prompt | model | StrOutputParser()

# RunnablePassthrough passes its input on, unchanged:
print(RunnablePassthrough().invoke({"text": "hi"}))

# .assign() keeps the input AND adds new keys, computed from it:
chain = (RunnablePassthrough.assign(summary=summarize)
         .assign(words=lambda data: len(data["summary"].split())))

result = chain.invoke({"text": "LangChain is a framework that connects language "
                               "models to tools, data and other models."})
print(list(result))
print(result["summary"], f"({result['words']} words)")
