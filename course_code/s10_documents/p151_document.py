# Prompt #151 - The Document object
# See what a Document holds, then let a real model answer from Documents.

from langchain.chat_models import init_chat_model
from langchain_core.documents import Document

doc = Document(
    page_content="Returns are free within 30 days.",   # the text
    metadata={"source": "returns.txt", "topic": "returns"},  # anything you like
    id="returns-1",                                    # optional
)
print("text:    ", doc.page_content)
print("metadata:", doc.metadata)
print("id:      ", doc.id)

# Loaders, splitters, vector stores and retrievers all pass Documents around.
docs = [Document(text, metadata={"source": "faq"})
        for text in ["We open at 10:00.", "Click and collect is free."]]
print(f"{len(docs)} documents, sources: {[d.metadata['source'] for d in docs]}")

# The idea behind RAG (Section 11): put Documents in the prompt, then ask.
context = "\n".join(d.page_content for d in [doc, *docs])
model = init_chat_model("anthropic:claude-haiku-5-5")
question = "Can I return a book I bought 3 weeks ago? One sentence."
reply = model.invoke(f"Answer only from these notes:\n{context}\n\n{question}")
print(reply.text)
