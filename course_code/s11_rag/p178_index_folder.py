# Prompt #178 - Project: indexing a folder of documents
# Run it twice: the second run embeds nothing. Then edit a file and run again.

import csv
import hashlib
from pathlib import Path

from langchain.embeddings import init_embeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from shop import DATA, EMBEDDINGS

DB_DIR = Path(__file__).with_name("project_db")


def load_folder(folder: Path) -> list[Document]:
    """Every .txt, .pdf and .csv file: one Document per file, page or row."""
    docs = []
    for path in sorted(folder.iterdir()):
        meta = {"source": path.name}
        if path.suffix == ".txt":
            docs.append(Document(path.read_text(encoding="utf-8"), metadata=meta))
        elif path.suffix == ".pdf":
            for number, page in enumerate(PdfReader(path).pages, start=1):
                docs.append(Document(page.extract_text(),
                                     metadata={**meta, "page": number}))
        elif path.suffix == ".csv":
            with path.open(encoding="utf-8", newline="") as file:
                for row in csv.DictReader(file):
                    docs.append(Document(f"Q: {row['question']}\n"
                                         f"A: {row['answer']}", metadata=meta))
    return docs


def open_index() -> Chroma:
    return Chroma(collection_name="lumen-project",
                  embedding_function=init_embeddings(EMBEDDINGS),
                  persist_directory=str(DB_DIR),
                  collection_metadata={"hnsw:space": "cosine"})


def update_index(store: Chroma, folder: Path = DATA) -> tuple[int, int, int]:
    """Embed only new chunks; delete chunks that are gone. Returns counts."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
    chunks = splitter.split_documents(load_folder(folder))
    # The id is a fingerprint of the text and source: same text, same id.
    wanted = {hashlib.sha256(f"{c.metadata}{c.page_content}".encode())
              .hexdigest(): c for c in chunks}
    stored = set(store.get(include=[])["ids"])

    new = [cid for cid in wanted if cid not in stored]
    gone = [cid for cid in stored if cid not in wanted]
    if new:
        store.add_documents([wanted[cid] for cid in new], ids=new)
    if gone:
        store.delete(ids=gone)
    return len(new), len(gone), len(wanted)


if __name__ == "__main__":
    added, deleted, total = update_index(open_index())
    print(f"index: {total} chunks ({added} embedded, {deleted} deleted)")
