# Prompt #150 - RAG without vectors: a keyword search
# Run prompts: "Can I return a book?" and "Can I send a book back?"

import re
from pathlib import Path

from langchain.chat_models import init_chat_model

DATA = Path(__file__).parent.parent / "data" / "lumen"
STOP = {"a", "an", "the", "i", "can", "do", "you", "to", "my", "is", "of", "in"}
paragraphs = [paragraph for path in sorted(DATA.glob("*.txt"))
              for paragraph in path.read_text(encoding="utf-8").split("\n\n")]


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP}


def keyword_search(question: str, k: int = 1) -> list[str]:
    """The paragraphs that share the most words with the question."""
    asked = words(question)
    ranked = sorted(paragraphs, key=lambda p: len(asked & words(p)), reverse=True)
    return ranked[:k]


model = init_chat_model("anthropic:claude-haiku-5-5")
for question in ["Can I return a book?", "Can I send a book back?"]:
    found = keyword_search(question)
    print(f"> {question}\n  found: {found[0][:60]}...")
    answer = model.invoke(f"Answer using only this text:\n{found[0]}\n\n"
                          f"Question: {question}")
    print(f"  {answer.text}")
