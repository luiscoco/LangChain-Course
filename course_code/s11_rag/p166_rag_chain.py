# Prompt #166 - Retrieve, format, prompt, answer
# Run prompts: "How much is shipping to Portugal?" and "Do you sell DVDs?"

from langchain.chat_models import init_chat_model
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

from shop import build_store

retriever = build_store().as_retriever(search_kwargs={"k": 3})


def join_chunks(docs) -> str:
    return "\n\n".join(doc.page_content for doc in docs)


prompt = ChatPromptTemplate.from_messages([
    ("system", "You answer questions about the Lumen Books shop. Use ONLY "
               "the context. If the answer is not there, say you don't know."),
    ("human", "Context:\n{context}\n\nQuestion: {question}"),
])
model = init_chat_model("anthropic:claude-haiku-5-5")

rag_chain = (
    {"context": retriever | join_chunks,    # 1. retrieve  2. format
     "question": RunnablePassthrough()}     #    the question, unchanged
    | prompt                                # 3. prompt
    | model                                 # 4. answer
    | StrOutputParser()
)

for question in ["How much is shipping to Portugal?", "Do you sell DVDs?"]:
    print(f"> {question}\n  {rag_chain.invoke(question)}")
