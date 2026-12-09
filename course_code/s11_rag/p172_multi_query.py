# Prompt #172 - Query rewriting and multi-query
# Run prompt: "my parcel never came and the book I got is ripped, what now??"

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

from shop import build_store, preview


class SearchQueries(BaseModel):
    queries: list[str] = Field(description="2 to 4 short search queries, "
                                           "one per topic in the question.")


store = build_store()
model = init_chat_model("anthropic:claude-haiku-5-5")  # a small, fast model
question = "my parcel never came and the book I got is ripped, what now??"

rewrite = model.with_structured_output(SearchQueries).invoke(
    "Rewrite this customer message as search queries for a bookshop's "
    f"help pages:\n{question}")

found = {}  # one search per query; the dict removes duplicate chunks
for query in rewrite.queries:
    print("query:", query)
    for doc in store.similarity_search(query, k=2):
        found[doc.id] = doc

print(f"{len(found)} different chunks:")
for doc in found.values():
    print("  ", preview(doc, 46))
