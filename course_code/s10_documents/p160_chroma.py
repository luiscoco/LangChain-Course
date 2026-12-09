# Prompt #160 - Chroma on disk
# Run it twice: the first run embeds and saves, the second only loads.
# pip install langchain-chroma

from pathlib import Path

from langchain.embeddings import init_embeddings
from langchain_chroma import Chroma

from lumen import EMBEDDINGS, load_chunks, preview

store = Chroma(
    collection_name="lumen",
    embedding_function=init_embeddings(EMBEDDINGS),
    persist_directory=str(Path(__file__).with_name("chroma_db")),  # a folder
    collection_metadata={"hnsw:space": "cosine"},  # compare by cosine
)

saved = len(store.get()["ids"])
if saved == 0:  # first run: embed the documents once
    chunks = load_chunks()
    store.add_documents(chunks, ids=[f"chunk-{i}" for i in range(len(chunks))])
    print(f"first run: embedded and saved {len(chunks)} chunks")
else:
    print(f"loaded {saved} chunks from disk: nothing to embed")

# Chroma's score is a DISTANCE: lower = closer.
for doc, distance in store.similarity_search_with_score(
        "Can I send a book back?", k=2):
    print(f"  {distance:.2f} {preview(doc, 44)}")
