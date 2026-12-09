# Prompt #78 - JsonOutputParser and PydanticOutputParser
# Run prompts: "Recommend one science-fiction book." / "... one fantasy book."

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import JsonOutputParser, PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel


class Book(BaseModel):
    title: str
    author: str
    year: int


model = init_chat_model("anthropic:claude-haiku-5-5")
prompt = ChatPromptTemplate.from_template("{question}\n\n{format_instructions}")

# A parser reads the model's TEXT, so it works with any model, even without tools.
parser = PydanticOutputParser(pydantic_object=Book)
instructions = parser.get_format_instructions()  # tells the model how to answer
print(instructions[:68], "...")

chain = prompt.partial(format_instructions=instructions) | model | parser
print(repr(chain.invoke({"question": "Recommend one science-fiction book."})))

# JsonOutputParser returns a plain dict. It also reads JSON inside ``` fences.
json_chain = (prompt.partial(format_instructions="Answer only with JSON: "
                             "title, author and year.")
              | model | JsonOutputParser())
print(json_chain.invoke({"question": "Recommend one fantasy book."}))
