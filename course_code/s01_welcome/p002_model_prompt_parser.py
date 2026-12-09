# Prompt #2 - LangChain in one example: prompt, model and parser
# Run prompt: "Good morning, how are you?" (translated into Spanish)

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_messages([          # 1. PROMPT
    ("system", "Translate into {language}. Reply with the translation only."),
    ("human", "{text}"),
])
model = init_chat_model("anthropic:claude-haiku-5-5")  # 2. MODEL
parser = StrOutputParser()                              # 3. PARSER

# The | operator joins the three steps into one chain.
chain = prompt | model | parser

answer = chain.invoke(
    {"language": "Spanish", "text": "Good morning, how are you?"}
)
print(answer)
print(isinstance(answer, str))  # True: the parser turned the AI message into text
