# Prompt #154 - RecursiveCharacterTextSplitter
# Split the returns page into chunks, then let a model title each chunk.

from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA = Path(__file__).parent.parent / "data" / "lumen"
text = (DATA / "returns.txt").read_text(encoding="utf-8")

splitter = RecursiveCharacterTextSplitter(
    chunk_size=250,         # at most 250 characters per chunk
    chunk_overlap=0,        # no repeated text between chunks (Lecture 76)
    add_start_index=True,   # remember where each chunk starts
)
# It tries to cut at "\n\n" (paragraphs), then "\n", then " ", then anywhere.
chunks = splitter.create_documents([text], metadatas=[{"source": "returns.txt"}])

print(f"{len(text)} characters -> {len(chunks)} chunks")
for chunk in chunks[:4]:
    line = " ".join(chunk.page_content.split())  # one line for printing
    print(f"  [start {chunk.metadata['start_index']:3}, "
          f"{len(chunk.page_content):3} chars] {line[:42]}...")

# Each chunk is small enough to send alone. batch() sends them in parallel:
model = init_chat_model("anthropic:claude-haiku-5-5")
prompts = [f"A plain-text title, at most 5 words, for:\n{c.page_content}"
           for c in chunks[:4]]
for number, reply in enumerate(model.batch(prompts), start=1):
    print(f"  chunk {number}: {reply.text.strip()}")
