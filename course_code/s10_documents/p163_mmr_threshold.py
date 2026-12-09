# Prompt #163 - MMR and score thresholds
# Run prompts: "How much does shipping cost?" and "Who won the 2022 World Cup?"

from langchain.embeddings import init_embeddings
from langchain_chroma import Chroma
from langchain_core.vectorstores import InMemoryVectorStore

from lumen import EMBEDDINGS, load_chunks, preview

chunks = load_chunks()
embeddings = init_embeddings(EMBEDDINGS)
store = InMemoryVectorStore.from_documents(chunks, embeddings)
question = "How much does shipping cost?"

# MMR (maximal marginal relevance): relevant AND different from each other.
similar = store.as_retriever(search_kwargs={"k": 3})
diverse = store.as_retriever(search_type="mmr", search_kwargs={
    "k": 3, "fetch_k": 10,   # pick 3 out of the 10 most similar
    "lambda_mult": 0.5})     # 1 = only similarity, 0 = only variety
for name, retriever in [("similarity", similar), ("mmr", diverse)]:
    print(f"{name}:")
    for doc in retriever.invoke(question):
        print("  ", preview(doc))

# A threshold: only chunks that are close enough, maybe none.
chroma = Chroma.from_documents(chunks, embeddings, collection_name="lumen-mmr",
                               collection_metadata={"hnsw:space": "cosine"})
strict = chroma.as_retriever(search_type="similarity_score_threshold",
                             search_kwargs={"score_threshold": 0.5, "k": 3})
for q in [question, "Who won the 2022 World Cup?"]:
    print(f"threshold 0.5: {q} -> {len(strict.invoke(q))} chunks")
