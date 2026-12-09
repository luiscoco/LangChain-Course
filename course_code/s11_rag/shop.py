"""Shared by the Section 11 files: the Lumen Books chunks, ready to search.

It reuses lumen.py from Section 10 (loading and splitting the documents).
"""
import sys
from pathlib import Path

from langchain.embeddings import init_embeddings
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore

sys.path.append(str(Path(__file__).resolve().parent.parent / "s10_documents"))
from lumen import (DATA, EMBEDDINGS, load_chunks,  # noqa: E402
                   load_documents, preview)

__all__ = ["DATA", "EMBEDDINGS", "build_store", "format_docs", "load_chunks",
           "load_documents", "preview"]


def build_store() -> InMemoryVectorStore:
    """Embed the shop's chunks into a new in-memory vector store."""
    return InMemoryVectorStore.from_documents(load_chunks(),
                                              init_embeddings(EMBEDDINGS))


def format_docs(docs: list[Document]) -> str:
    """Chunks as numbered <doc> blocks with their source, for the prompt."""
    blocks = []
    for number, doc in enumerate(docs, start=1):
        source = doc.metadata["source"]
        if "page" in doc.metadata:
            source += f", page {doc.metadata['page']}"
        blocks.append(f'<doc id="{number}" source="{source}">\n'
                      f"{doc.page_content}\n</doc>")
    return "\n".join(blocks)
