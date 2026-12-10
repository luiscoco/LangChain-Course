# Prompt #173 - Hybrid search with BM25
# Run prompt: "What is help@lumenbooks.example for?"   (pip install rank-bm25)

import re

from rank_bm25 import BM25Okapi

from shop import build_store, load_chunks, preview

chunks = load_chunks()
store = build_store()
question = "What is help@lumenbooks.example for?"


def tokens(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


# Keyword search: BM25 scores chunks by shared words (rare words count more).
bm25 = BM25Okapi([tokens(chunk.page_content) for chunk in chunks])
scores = bm25.get_scores(tokens(question))
keyword_hits = [chunks[i] for i in sorted(range(len(chunks)),
                                          key=lambda i: -scores[i])[:4]]

# Vector search: chunks with a similar meaning.
vector_hits = store.similarity_search(question, k=4)


def fuse(*rankings, k: int = 60) -> list:
    """Reciprocal rank fusion: points for a high rank in ANY list."""
    points, docs = {}, {}
    for ranking in rankings:
        for rank, doc in enumerate(ranking):
            key = doc.page_content
            points[key] = points.get(key, 0) + 1 / (k + rank + 1)
            docs[key] = doc
    return [docs[key] for key in sorted(points, key=points.get, reverse=True)]


for name, hits in [("keyword", keyword_hits), ("vector", vector_hits),
                   ("hybrid", fuse(keyword_hits, vector_hits))]:
    print(f"{name:8}", preview(hits[0], 50))
