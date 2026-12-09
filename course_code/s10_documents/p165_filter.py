# Prompt #165 - Filtering by metadata
# Run prompt: "What should I do with a damaged book?" (for customers, for staff)

from langchain.embeddings import init_embeddings
from langchain_chroma import Chroma
from langchain_core.vectorstores import InMemoryVectorStore

from lumen import EMBEDDINGS, load_chunks, preview

chunks = load_chunks()  # metadata "audience": "customers" or "staff"
embeddings = init_embeddings(EMBEDDINGS)
question = "What should I do with a damaged book?"

store = InMemoryVectorStore.from_documents(chunks, embeddings)
for audience in ["customers", "staff"]:
    # InMemoryVectorStore: the filter is a function, Document -> bool
    found = store.similarity_search(
        question, k=1, filter=lambda doc: doc.metadata["audience"] == audience)
    print(f"{audience}:", preview(found[0]))

# Chroma (and most stores): the filter is a dict, run inside the database.
chroma = Chroma.from_documents(chunks, embeddings, collection_name="lumen-filter")
found = chroma.similarity_search(question, k=1, filter={"audience": "customers"})
print("chroma, customers only:", found[0].metadata["source"])
