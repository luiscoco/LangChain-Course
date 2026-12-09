# Prompt #177 - Rewriting follow-ups into standalone questions
# Run prompts: "How much is shipping to Portugal?"
#              then "And to the Canary Islands?"

from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, HumanMessage

from shop import build_store, format_docs

retriever = build_store().as_retriever(search_kwargs={"k": 3})
model = init_chat_model("anthropic:claude-haiku-5-5")
rewriter = init_chat_model("anthropic:claude-haiku-5-5")
history = []


def standalone(question: str) -> str:
    """Turn a follow-up ("And to the Canaries?") into a full question."""
    if not history:
        return question
    chat = "\n".join(f"{m.type}: {m.text}" for m in history[-4:])
    return rewriter.invoke(
        f"Conversation:\n{chat}\n\nRewrite the last question so it makes "
        f"sense on its own. Reply with the question only.\n\n{question}").text


for question in ["How much is shipping to Portugal?",
                 "And to the Canary Islands?"]:
    search = standalone(question)
    context = format_docs(retriever.invoke(search))  # search the FULL question
    answer = model.invoke([*history, HumanMessage(
        f"<documents>\n{context}\n</documents>\n\n{question}")]).text
    history += [HumanMessage(question), AIMessage(answer)]
    print(f"> {question}\n  search: {search!r}\n  {answer}")
