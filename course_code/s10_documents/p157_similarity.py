# Prompt #157 - Comparing sentences by similarity
# Run: which sentences are closest in meaning to "Can I return a book?"

import numpy as np
from langchain.embeddings import init_embeddings

embeddings = init_embeddings("ollama:nomic-embed-text")
question = "Can I return a book?"
sentences = ["How do I send a book back?", "Refunds take 5 working days.",
             "Is the shop open on Sunday?", "Can I return a cat to the shelter?"]

query = np.array(embeddings.embed_query(question))
vectors = np.array(embeddings.embed_documents(sentences))


def cosine(a: np.ndarray, b: np.ndarray) -> float:
    """1.0 = same direction (same meaning); near 0 = unrelated."""
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


scores = [cosine(query, vector) for vector in vectors]
print(f"closest to {question!r}:")
for score, sentence in sorted(zip(scores, sentences), reverse=True):
    print(f"  {score:.2f}  {sentence}")
