# Prompt #158 - InMemoryVectorStore
# Run prompt: "Can I send a book back?"

from langchain.embeddings import init_embeddings
from langchain_core.vectorstores import InMemoryVectorStore

from lumen import EMBEDDINGS, load_chunks, preview

chunks = load_chunks()  # the shop's pages and handbook, in chunks (lumen.py)

store = InMemoryVectorStore(embedding=init_embeddings(EMBEDDINGS))
ids = store.add_documents(chunks)  # embeds every chunk and keeps the vectors
print(f"stored {len(ids)} chunks")

for doc in store.similarity_search("Can I send a book back?", k=3):
    print("-", preview(doc, 55))
