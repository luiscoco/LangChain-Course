# Prompt #62 - Inspecting a chain with get_graph
# No API key needed: inspecting a chain does not call the model.
# Drawing needs one extra package:  pip install grandalf

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from_template("Tell me one fun fact about {animal}.")
model = init_chat_model("anthropic:claude-haiku-5-5")
chain = prompt | model | StrOutputParser()

# What goes in and what comes out, as JSON Schema:
print("Input: ", chain.input_schema.model_json_schema()["required"])
print("Output:", chain.output_schema.model_json_schema()["type"])

# The steps, drawn in the terminal:
chain.get_graph().print_ascii()
