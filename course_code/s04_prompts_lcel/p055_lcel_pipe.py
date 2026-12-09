# Prompt #55 - prompt | model | parser
# Run prompt: "Tell me one fun fact about otters. One sentence."

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_template(
    "Tell me one fun fact about {animal}. One sentence.")
model = init_chat_model("anthropic:claude-haiku-5-5")
parser = StrOutputParser()

# Step by step: each step's output is the next step's input.
prompt_value = prompt.invoke({"animal": "otters"})  # dict -> PromptValue
message = model.invoke(prompt_value)                # PromptValue -> AIMessage
text = parser.invoke(message)                       # AIMessage -> str
print(type(prompt_value).__name__, "->", type(message).__name__, "-> str:",
      isinstance(text, str))

# The same three steps as one chain, with the | (pipe) operator:
chain = prompt | model | parser
print(chain.invoke({"animal": "otters"}))
