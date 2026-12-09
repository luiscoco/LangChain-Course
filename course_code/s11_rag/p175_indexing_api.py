# Prompt #175 - The indexing API and a record manager
# No model call: index the documents three times, with one change.

from langchain.embeddings import init_embeddings
from langchain_core.documents import Document
from langchain_core.indexing import InMemoryRecordManager, index
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from shop import EMBEDDINGS, load_documents

store = InMemoryVectorStore(embedding=init_embeddings(EMBEDDINGS))
records = InMemoryRecordManager(namespace="lumen")  # what was indexed, when
records.create_schema()
splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)


def update(docs: list[Document], label: str) -> None:
    result = index(splitter.split_documents(docs), records, store,
                   cleanup="incremental",   # remove old chunks of changed files
                   source_id_key="source",  # which file a chunk comes from
                   key_encoder="sha256")    # how chunks are fingerprinted
    print(f"{label:14} added {result['num_added']:2}, skipped "
          f"{result['num_skipped']:2}, deleted {result['num_deleted']}")


docs = load_documents()
update(docs, "first run:")
update(docs, "nothing new:")

docs[0] = Document(docs[0].page_content.replace("Sunday: 10:00 to 14:00",
                                                "Sunday: 10:00 to 16:00"),
                   metadata=docs[0].metadata)  # new Sunday hours
update(docs, "hours changed:")
