# Prompt #162 - as_retriever and k
# Run prompts: "Can I send a book back?", then two questions in one batch

from langchain.embeddings import init_embeddings
from langchain_core.vectorstores import InMemoryVectorStore

from lumen import EMBEDDINGS, load_chunks, preview

store = InMemoryVectorStore.from_documents(load_chunks(),
                                           init_embeddings(EMBEDDINGS))

retriever = store.as_retriever(search_kwargs={"k": 2})  # 2 chunks per question

docs = retriever.invoke("Can I send a book back?")  # a question in, Documents out
for doc in docs:
    print("-", preview(doc, 55))

# A retriever is a Runnable: batch, stream and chains (Section 11) work too.
questions = ["Is the shop open on Sunday?", "How much is shipping to Portugal?"]
for question, found in zip(questions, retriever.batch(questions)):
    print(f"{question} -> {[d.metadata['source'] for d in found]}")
