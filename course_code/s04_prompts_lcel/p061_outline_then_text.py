# Prompt #61 - An outline first, then the text
# Run prompts: a 3-point outline about "learning to code at 40", then an 80-word post from it

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

model = init_chat_model("anthropic:claude-haiku-5-5")
parser = StrOutputParser()

outline = ChatPromptTemplate.from_template(
    "Write a 3-point outline for a short blog post about {topic}. "
    "Points only, one line each.") | model | parser

post = ChatPromptTemplate.from_template(
    "Write a blog post of about 80 words that follows this outline:\n"
    "{outline}") | model | parser

# Call 1 adds "outline"; call 2 reads it and adds "post".
chain = RunnablePassthrough.assign(outline=outline).assign(post=post)

result = chain.invoke({"topic": "learning to code at 40"})
print("OUTLINE\n" + result["outline"])
print("\nPOST\n" + result["post"])
