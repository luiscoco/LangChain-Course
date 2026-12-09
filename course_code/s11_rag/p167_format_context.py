# Prompt #167 - Formatting the context
# Run prompt: "Who must approve a refund of 80 euros?"

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate

from shop import build_store, format_docs

retriever = build_store().as_retriever(search_kwargs={"k": 3})
question = "Who must approve a refund of 80 euros?"

docs = retriever.invoke(question)
context = format_docs(docs)  # <doc id="1" source="..."> ... </doc>
print(context.split("\n")[0], "...")  # the first tag

prompt = ChatPromptTemplate.from_messages([
    ("system", "Answer from the documents only. After each fact, cite the "
               "document id in brackets, like [2]."),
    ("human", "<documents>\n{context}\n</documents>\n\nQuestion: {question}"),
])
model = init_chat_model("anthropic:claude-haiku-5-5")
answer = (prompt | model).invoke({"context": context, "question": question})
print(answer.text)
