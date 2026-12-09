# Prompt #174 - Reranking
# Run prompt: "Can I get a refund for a damaged book I bought online?"

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

from shop import build_store, format_docs, preview


class Ranking(BaseModel):
    ids: list[int] = Field(description="Document ids, most useful first. "
                                       "Leave out documents that don't help.")


store = build_store()
reranker = init_chat_model("anthropic:claude-haiku-5-5")  # cheap and fast
question = "Can I get a refund for a damaged book I bought online?"

candidates = store.similarity_search(question, k=8)  # 1. many, quickly
ranking = reranker.with_structured_output(Ranking).invoke(  # 2. a closer look
    f"<documents>\n{format_docs(candidates)}\n</documents>\n\n"
    f"Which documents best answer: {question}")
best = [candidates[i - 1] for i in ranking.ids[:3]]  # 3. keep the top 3

print("vector order: ", [c.metadata["source"] for c in candidates[:3]])
print("after rerank:")
for doc in best:
    print("  ", preview(doc, 50))
