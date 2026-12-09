# Prompt #149 - The RAG steps: load, split, embed, store, retrieve
# Run prompt: "How long does delivery to Portugal take?"
# Needs Ollama with: ollama pull nomic-embed-text (free, runs on your PC)

from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain.embeddings import init_embeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA = Path(__file__).parent.parent / "data" / "lumen"
question = "How long does delivery to Portugal take?"

# 1. Load: the shop's pages as plain text
texts = [path.read_text(encoding="utf-8") for path in sorted(DATA.glob("*.txt"))]

# 2. Split: small pieces, so we can send only the useful ones
splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=0)
chunks = splitter.create_documents(texts)

# 3 + 4. Embed every chunk (text -> numbers) and store the vectors
embeddings = init_embeddings("ollama:nomic-embed-text")
store = InMemoryVectorStore.from_documents(chunks, embeddings)

# 5. Retrieve: the chunks closest in meaning to the question
found = store.similarity_search(question, k=2)
print(f"{len(texts)} files -> {len(chunks)} chunks -> {len(found)} found")

# ...then the model answers from those chunks only
context = "\n\n".join(doc.page_content for doc in found)
model = init_chat_model("anthropic:claude-haiku-5-5")
answer = model.invoke(f"Answer using only this text:\n{context}\n\n"
                      f"Question: {question}")
print(answer.text)
