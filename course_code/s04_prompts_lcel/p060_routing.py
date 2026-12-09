# Prompt #60 - Routing with a function
# Run prompts: "What is 12 x 7?" (math route) and "Why do leaves fall?" (general route)

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

model = init_chat_model("anthropic:claude-haiku-5-5")
parser = StrOutputParser()

math_prompt = ChatPromptTemplate.from_template(
    "You are a math tutor. Show the steps in one line: {question}")
general_prompt = ChatPromptTemplate.from_template(
    "Answer in one short sentence: {question}")

math_chain = math_prompt | model | parser
general_chain = general_prompt | model | parser


def route(data: dict):
    # A function can return a chain: LangChain then runs it with the same input.
    if any(char.isdigit() for char in data["question"]):
        return math_chain
    return general_chain


chain = RunnableLambda(route)
for question in ["What is 12 x 7?", "Why do leaves fall?"]:
    print(f"{question:<20} {chain.invoke({'question': question})}")
