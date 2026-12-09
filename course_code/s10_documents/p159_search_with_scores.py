# Prompt #159 - similarity_search with scores
# Run prompts: "Can I send a book back?" and "Who won the 2022 World Cup?"

from langchain.embeddings import init_embeddings
from langchain_core.vectorstores import InMemoryVectorStore

from lumen import EMBEDDINGS, load_chunks, preview

store = InMemoryVectorStore.from_documents(load_chunks(),
                                           init_embeddings(EMBEDDINGS))

for question in ["Can I send a book back?", "Who won the 2022 World Cup?"]:
    print(f"> {question}")
    # A score for each result: cosine similarity, higher = closer.
    for doc, score in store.similarity_search_with_score(question, k=2):
        print(f"  {score:.2f} {preview(doc, 44)}")
