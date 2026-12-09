# Prompt #242 - langchain-classic and legacy chains
# Old code from LangChain 0.x, and the same thing in LangChain 1.x.

import warnings

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

model = init_chat_model("anthropic:claude-haiku-5-5")
prompt = PromptTemplate.from_template("Translate to French: {text}")

# BEFORE: LLMChain lives on in langchain-classic (pip install langchain-classic)
from langchain_classic.chains import LLMChain  # noqa: E402

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    old_chain = LLMChain(llm=model, prompt=prompt)
    print("old:", old_chain.invoke({"text": "Good morning"})["text"])
print("warning:", str(caught[0].message)[:60], "...")

# AFTER: the same chain with LCEL (Section 4)
new_chain = prompt | model | StrOutputParser()
print("new:", new_chain.invoke({"text": "Good morning"}))
