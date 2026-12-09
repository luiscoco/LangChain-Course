# Prompt #170 - An answer model with sources
# Run prompt: "Can I return an e-book I already downloaded?"

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

from shop import build_store, format_docs


class CitedAnswer(BaseModel):
    """An answer to the user, based only on the given documents."""
    answer: str = Field(description="The answer, in one or two sentences.")
    source_ids: list[int] = Field(
        description="The ids of the documents that support the answer.")


retriever = build_store().as_retriever(search_kwargs={"k": 3})
model = init_chat_model("anthropic:claude-haiku-5-5")
question = "Can I return an e-book I already downloaded?"

docs = retriever.invoke(question)
result = model.with_structured_output(CitedAnswer).invoke(
    f"<documents>\n{format_docs(docs)}\n</documents>\n\nQuestion: {question}")

print(result.answer)
for source_id in result.source_ids:
    doc = docs[source_id - 1]  # ids start at 1
    print(f"  [{source_id}] {doc.metadata['source']}: "
          f"{' '.join(doc.page_content.split())[:50]}...")
