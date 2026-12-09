# Prompt #153 - Your own loader with BaseLoader
# A loader for the shop's FAQ file (faq.csv), then a real answer from it.

import csv
from collections.abc import Iterator
from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain_core.document_loaders import BaseLoader
from langchain_core.documents import Document

DATA = Path(__file__).parent.parent / "data" / "lumen"


class FaqLoader(BaseLoader):
    """One Document per FAQ row; the category goes in the metadata."""

    def __init__(self, path: Path):
        self.path = path

    def lazy_load(self) -> Iterator[Document]:  # yields one Document at a time
        with self.path.open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                yield Document(f"Q: {row['question']}\nA: {row['answer']}",
                               metadata={"source": self.path.name,
                                         "category": row["category"]})


loader = FaqLoader(DATA / "faq.csv")
docs = loader.load()  # BaseLoader gives you load() for free: a list
print(f"{len(docs)} documents")
print(docs[1].page_content)
print(docs[1].metadata)

orders = [d for d in loader.lazy_load() if d.metadata["category"] == "orders"]
print("about orders:", len(orders))

# The metadata let us pick only the "orders" answers to show the model:
faq = "\n\n".join(d.page_content for d in orders)
model = init_chat_model("anthropic:claude-haiku-5-5")
question = "How do I track my order? One line."
reply = model.invoke(f"Use this FAQ:\n{faq}\n\n{question}")
print("model:", reply.text)
