# Prompt #54 - Asking the model to say "I don't know"
# Run prompts: three questions about a shop, two of them not answered by the facts

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate

SYSTEM = """\
Answer ONLY from the facts below.
If the facts do not contain the answer, reply exactly: I don't know.
Do not guess.

Facts:
{facts}"""

FACTS = ("Lumen Books opens at 9:30 and closes at 19:00. "
         "It sells books and coffee.")

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    ("human", "{question}"),
])
model = init_chat_model("anthropic:claude-haiku-5-5")

for question in ["When does the shop close?",
                 "What is the owner's name?",
                 "Is there parking?"]:
    messages = prompt.invoke({"facts": FACTS, "question": question})
    print(f"{question:<28} {model.invoke(messages).text}")
