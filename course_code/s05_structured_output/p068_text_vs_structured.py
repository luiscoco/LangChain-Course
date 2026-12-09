# Prompt #68 - Plain text vs structured output
# Run prompt: "Get the name, email and phone from this signature: ..."

from langchain.chat_models import init_chat_model
from pydantic import BaseModel

SIGNATURE = """Best regards,
Marta Ruiz | Head of Sales, Norte Foods
marta.ruiz@nortefoods.example | +34 600 123 456"""

model = init_chat_model("anthropic:claude-haiku-5-5")
question = f"Get the name, email and phone from this signature:\n{SIGNATURE}"

# 1. Plain text: easy for a person to read, hard for code to use.
text = model.invoke(question).text
print(text)
print("Where is the email? Code would have to search the text for it.\n")


# 2. Structured output: a Python object with exactly the fields you asked for.
class Contact(BaseModel):
    name: str
    email: str
    phone: str


contact = model.with_structured_output(Contact).invoke(question)
print("Name: ", contact.name)
print("Email:", contact.email)
