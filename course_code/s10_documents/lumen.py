"""Shared by the Section 10 files: load and split the Lumen Books documents.

The files are in course_code/data/lumen: four customer pages (.txt)
and a staff handbook (.pdf).
"""
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

DATA = Path(__file__).resolve().parent.parent / "data" / "lumen"
EMBEDDINGS = "ollama:nomic-embed-text"  # or "openai:text-embedding-3-small"...


def load_documents() -> list[Document]:
    """One Document per text file, and one per page of the handbook."""
    docs = [Document(path.read_text(encoding="utf-8"),
                     metadata={"source": path.name, "audience": "customers"})
            for path in sorted(DATA.glob("*.txt"))]
    reader = PdfReader(DATA / "handbook.pdf")
    docs += [Document(page.extract_text(),
                      metadata={"source": "handbook.pdf", "page": number,
                                "audience": "staff"})
             for number, page in enumerate(reader.pages, start=1)]
    return docs


def load_chunks(chunk_size: int = 300, chunk_overlap: int = 50) -> list[Document]:
    """The documents split into chunks; each chunk keeps its metadata."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap, add_start_index=True)
    return splitter.split_documents(load_documents())


def preview(doc: Document, length: int = 50) -> str:
    """One line for printing: the source and the start of the text."""
    text = " ".join(doc.page_content.split())  # no line breaks
    return f"[{doc.metadata['source']}] {text[:length]}..."
