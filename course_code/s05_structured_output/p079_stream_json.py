# Prompt #79 - Streaming partial JSON
# Run prompt: "Invent a coffee shop. Answer only with JSON: name and menu."

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_template(
    "Invent a {kind}. Answer only with JSON with the keys name (2 words) "
    "and menu (a list of 3 items, 1 or 2 words each).")
model = init_chat_model("anthropic:claude-haiku-5-5")
chain = prompt | model | JsonOutputParser()

# Each chunk is the WHOLE object so far. It grows as the tokens arrive.
for partial in chain.stream({"kind": "coffee shop"}):
    print(partial)
