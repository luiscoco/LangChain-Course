# Prompt #231 - An LLM-as-a-judge evaluator
# A second model grades each answer against the reference answer.

from langchain.chat_models import init_chat_model
from langsmith import evaluate
from pydantic import BaseModel, Field

from p230_evaluate import target


class Grade(BaseModel):
    reasoning: str = Field(description="One sentence: why this grade.")
    correct: bool = Field(description="True if the answer has the same facts "
                                      "as the reference. Wording may differ.")


judge = init_chat_model("anthropic:claude-haiku-5-5")
judge = judge.with_structured_output(Grade)

JUDGE_PROMPT = """You grade a bookshop assistant.
Question: {question}
Reference answer: {reference}
Assistant answer: {answer}"""


def correct(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
    grade = judge.invoke(JUDGE_PROMPT.format(
        question=inputs["question"], reference=reference_outputs["answer"],
        answer=outputs["answer"]))
    return {"key": "correct", "score": grade.correct,
            "comment": grade.reasoning}


if __name__ == "__main__":
    results = evaluate(target, data="lumen-faq", evaluators=[correct],
                       experiment_prefix="judge")
    for row in results:
        grade = row["evaluation_results"]["results"][0]
        question = row["example"].inputs["question"]
        print("PASS" if grade.score else "FAIL", question)
        print("    ", grade.comment)
