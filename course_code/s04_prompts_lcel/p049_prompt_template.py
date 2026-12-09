# Prompt #49 - PromptTemplate
# Run prompt: the filled template "Write a two-line poem about coffee."

from langchain.chat_models import init_chat_model
from langchain_core.prompts import PromptTemplate

# {length} and {topic} are variables: blanks you fill in later.
template = PromptTemplate.from_template("Write a {length} poem about {topic}.")
print(template.input_variables)

# invoke() fills the blanks and returns a PromptValue
prompt = template.invoke({"length": "two-line", "topic": "coffee"})
print(prompt.to_string())

# format() returns the plain string directly
print(template.format(length="short", topic="rain"))

# Forget a variable and the template tells you which one:
try:
    template.invoke({"topic": "coffee"})
except KeyError as error:
    print("KeyError:", error.args[0].split(".")[0])

# A model accepts the PromptValue as it is (Lecture 29 pipes the two together):
model = init_chat_model("anthropic:claude-haiku-5-5")
print(model.invoke(prompt).text)
