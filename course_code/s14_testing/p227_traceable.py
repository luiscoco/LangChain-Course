# Prompt #227 - @traceable
# Your own functions appear in the trace, with LangChain calls inside them.
# Run prompt: "Is Kindred a good gift for my sister?"

from langchain.chat_models import init_chat_model
from langsmith import traceable

from lumen_app import BOOKS

model = init_chat_model("anthropic:claude-haiku-5-5")


@traceable(run_type="retriever")  # plain Python, now visible in LangSmith
def find_books(question: str) -> list[str]:
    words = question.lower().replace("?", "").split()
    return [f"{name}: {price:.2f} EUR, {copies} in stock"
            for key, (name, copies, price) in BOOKS.items() if key in words]


@traceable(name="gift-advice")
def gift_advice(question: str) -> str:
    books = find_books(question)
    reply = model.invoke(f"Books: {books}\nAnswer in one sentence: {question}")
    return reply.text


def print_tree(run, depth: int = 0):  # LangSmith calls this when the run ends
    print(f"{'  ' * depth}{run.name} [{run.run_type}]")
    for child in run.child_runs:
        print_tree(child, depth + 1)


answer = gift_advice("Is Kindred a good gift for my sister?",
                     langsmith_extra={"on_end": print_tree})
print(answer)
