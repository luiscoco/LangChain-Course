# Prompt #171 - Checking that the sources exist
# Run prompt: "What should staff do with a damaged book?"

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

from shop import build_store, format_docs


class Quote(BaseModel):
    source_id: int = Field(description="The id of the document.")
    quote: str = Field(description="The exact words from that document.")


class QuotedAnswer(BaseModel):
    """An answer with exact quotes that support it."""
    answer: str
    quotes: list[Quote]


def normalize(text: str) -> str:
    return " ".join(text.lower().split())  # ignore case and line breaks


retriever = build_store().as_retriever(search_kwargs={"k": 3})
model = init_chat_model("anthropic:claude-haiku-5-5")
question = "What should staff do with a damaged book?"

docs = retriever.invoke(question)
result = model.with_structured_output(QuotedAnswer).invoke(
    f"<documents>\n{format_docs(docs)}\n</documents>\n\nQuestion: {question}\n"
    "Quote the exact words that support your answer.")
print(result.answer)

# A made-up quote, as a model might write one, to see the check catch it:
result.quotes.append(Quote(source_id=1, quote="Staff must keep the damaged "
                                              "copy for the supplier."))
for quote in result.quotes:  # trust, but check in code
    found = (1 <= quote.source_id <= len(docs) and normalize(quote.quote)
             in normalize(docs[quote.source_id - 1].page_content))
    print(f"  {'OK ' if found else 'NOT FOUND'} [{quote.source_id}] "
          f"{quote.quote!r}")
