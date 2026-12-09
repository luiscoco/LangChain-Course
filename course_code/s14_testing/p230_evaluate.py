# Prompt #230 - evaluate() with a code evaluator
# Needs LANGSMITH_API_KEY and the dataset from Prompt #229.

from langsmith import evaluate

from lumen_app import build_agent

agent = build_agent("anthropic:claude-haiku-5-5")


def target(inputs: dict) -> dict:
    """Runs the app on one example: dataset inputs in, outputs out."""
    result = agent.invoke({"messages": [("user", inputs["question"])]})
    return {"answer": result["messages"][-1].text}


def has_key_fact(outputs: dict, reference_outputs: dict) -> bool:
    """A code evaluator: is the key fact in the answer?"""
    fact = reference_outputs["must_include"].lower()
    return fact in outputs["answer"].lower()


if __name__ == "__main__":
    results = evaluate(target, data="lumen-faq", evaluators=[has_key_fact],
                       experiment_prefix="haiku-agent")
    scores = []
    for row in results:
        score = row["evaluation_results"]["results"][0].score
        scores.append(score)
        print("PASS" if score else "FAIL", row["example"].inputs["question"])
    print(f"has_key_fact: {sum(scores)}/{len(scores)}")
