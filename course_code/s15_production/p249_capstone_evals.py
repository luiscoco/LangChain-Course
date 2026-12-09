# Prompt #249 - Capstone evals in LangSmith
# Needs LANGSMITH_API_KEY. Run it before every release: it is a quality gate.

import uuid

from langchain.chat_models import init_chat_model
from langsmith import Client, evaluate
from pydantic import BaseModel, Field

from p244_requirements import Settings
from p246_helpdesk_agent import build_helpdesk, to_reply

NAME = "lumen-helpdesk"
EXAMPLES = [
    ({"message": "Can I return a book after two weeks?"},
     {"answer": "Yes: within 30 days, unread, with the receipt.",
      "source": "returns.txt"}),
    ({"message": "When do you open on Sunday?"},
     {"answer": "From 10:00 to 14:00.", "source": "hours.txt"}),
    ({"message": "How do I join the Lumen Club?"},
     {"answer": "Sign up for free in the shop or online with your email.",
      "source": "loyalty.txt"}),
    ({"message": "Do you deliver to Portugal?"},
     {"answer": "Yes: 3 working days, 5.90 EUR.", "source": "shipping.txt"}),
]

client = Client()
if not client.has_dataset(dataset_name=NAME):
    dataset = client.create_dataset(NAME)
    client.create_examples(dataset_id=dataset.id, examples=[
        {"inputs": inputs, "outputs": outputs} for inputs, outputs in EXAMPLES])

helpdesk = build_helpdesk(Settings.from_env())


def target(inputs: dict) -> dict:
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}  # fresh chat
    result = helpdesk.invoke({"messages": [("user", inputs["message"])]}, config)
    return to_reply(result).model_dump()


def cites_right_page(outputs: dict, reference_outputs: dict) -> bool:
    return reference_outputs["source"] in outputs["sources"]


class Grade(BaseModel):
    reasoning: str = Field(description="One sentence: why this grade.")
    correct: bool = Field(description="Same facts as the reference answer.")


judge = init_chat_model("anthropic:claude-haiku-5-5")
judge = judge.with_structured_output(Grade)


def correct(inputs: dict, outputs: dict, reference_outputs: dict) -> dict:
    grade = judge.invoke(f"Question: {inputs['message']}\n"
                         f"Reference: {reference_outputs['answer']}\n"
                         f"Answer: {outputs['answer']}")
    return {"key": "correct", "score": grade.correct, "comment": grade.reasoning}


results = evaluate(target, data=NAME, evaluators=[correct, cites_right_page],
                   experiment_prefix="helpdesk-v1")
totals = {"correct": 0, "cites_right_page": 0}
for row in results:
    for grade in row["evaluation_results"]["results"]:
        totals[grade.key] += grade.score
print(" | ".join(f"{key} {n}/{len(EXAMPLES)}" for key, n in totals.items()))
passed = totals["correct"] == len(EXAMPLES)  # the gate: every answer correct
print("Quality gate:", "PASSED" if passed else "FAILED: don't release")
