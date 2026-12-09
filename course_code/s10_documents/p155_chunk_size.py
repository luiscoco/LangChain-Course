# Prompt #155 - Choosing chunk_size and chunk_overlap
# No model call: the same documents with four settings.

from langchain_text_splitters import RecursiveCharacterTextSplitter

from lumen import load_documents

docs = load_documents()  # 4 text files + 3 handbook pages (lumen.py)

for size, overlap in [(100, 0), (300, 0), (300, 100), (1000, 0)]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=size,
                                              chunk_overlap=overlap)
    chunks = splitter.split_documents(docs)
    average = sum(len(c.page_content) for c in chunks) / len(chunks)
    print(f"size {size:4}, overlap {overlap:3}: {len(chunks):3} chunks, "
          f"average {average:3.0f} characters")

# Overlap: the end of one chunk is repeated at the start of the next.
paragraph = docs[2].page_content.split("\n\n")[1]  # from returns.txt
splitter = RecursiveCharacterTextSplitter(chunk_size=70, chunk_overlap=20)
for chunk in splitter.split_text(paragraph)[:2]:
    print(f"  {chunk!r}")
