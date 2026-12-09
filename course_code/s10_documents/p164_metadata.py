# Prompt #164 - Source and page metadata
# Run prompt: "Who must approve a big refund?"

from langchain.embeddings import init_embeddings
from langchain_core.vectorstores import InMemoryVectorStore

from lumen import EMBEDDINGS, load_chunks

chunks = load_chunks()  # every chunk keeps the metadata of its document
print("a text chunk:", chunks[0].metadata)
print("a PDF chunk: ", chunks[-1].metadata)

store = InMemoryVectorStore.from_documents(chunks, init_embeddings(EMBEDDINGS))


def cite(metadata: dict) -> str:
    """A short source for the user: file name, plus the page for PDFs."""
    page = f", page {metadata['page']}" if "page" in metadata else ""
    return metadata["source"] + page


for doc in store.similarity_search("Who must approve a big refund?", k=2):
    text = " ".join(doc.page_content.split())
    print(f"[{cite(doc.metadata)}] {text[:50]}...")
