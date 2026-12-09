# Prompt #161 - Production stores such as PGVector
# Needs PostgreSQL with pgvector (Docker, see the lesson) and:
# pip install langchain-postgres

import os

from langchain.embeddings import init_embeddings

from lumen import EMBEDDINGS, load_chunks, preview

PG_URL = os.getenv("PG_URL")  # never write passwords in the code

if PG_URL is None:
    print("PG_URL is not set. Start PostgreSQL with Docker, then run:")
    print('  $env:PG_URL = "postgresql+psycopg://langchain:langchain'
          '@localhost:6024/langchain"')
else:
    from langchain_postgres import PGEngine, PGVectorStore

    engine = PGEngine.from_connection_string(url=PG_URL)
    engine.init_vectorstore_table(table_name="lumen_chunks",
                                  vector_size=768,  # nomic-embed-text size
                                  overwrite_existing=True)
    store = PGVectorStore.create_sync(
        engine=engine, table_name="lumen_chunks",
        embedding_service=init_embeddings(EMBEDDINGS))

    store.add_documents(load_chunks())  # the same methods as before
    for doc in store.similarity_search("Can I send a book back?", k=2):
        print("-", preview(doc, 55))
