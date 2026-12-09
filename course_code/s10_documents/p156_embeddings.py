# Prompt #156 - Creating embeddings
# Needs Ollama: ollama pull nomic-embed-text

from langchain.embeddings import init_embeddings

# Like init_chat_model, but for embedding models: "provider:model".
embeddings = init_embeddings("ollama:nomic-embed-text")  # free, on your PC

vector = embeddings.embed_query("Can I return a book?")  # one text
print("numbers in one vector:", len(vector))
print("the first five:", [round(number, 3) for number in vector[:5]])

vectors = embeddings.embed_documents([  # many texts in one call
    "Returns are free within 30 days.",
    "Delivery to Portugal takes 3 working days.",
])
print("documents embedded:", len(vectors), "x", len(vectors[0]), "numbers")
