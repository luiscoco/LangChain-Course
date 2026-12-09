# Prompt #232 - Comparing two prompts in an experiment
# Same dataset, same evaluators, two system prompts: which one is better?

from langsmith import evaluate

from lumen_app import build_agent
from p230_evaluate import has_key_fact

PROMPTS = {
    "prompt-a": "You help customers of a bookshop.",
    "prompt-b": ("You are Lumen Books' assistant. Always check stock and orders "
                 "with the tools. We open Mon-Fri 10:00-20:00, Sat 10:00-21:00, "
                 "Sun 10:00-14:00. Answer in one or two short sentences."),
}


def short(outputs: dict) -> bool:
    """Customers read on a phone: 200 characters at most."""
    return len(outputs["answer"]) <= 200


for name, system_prompt in PROMPTS.items():
    agent = build_agent("anthropic:claude-haiku-5-5", system_prompt=system_prompt)

    def target(inputs: dict) -> dict:
        result = agent.invoke({"messages": [("user", inputs["question"])]})
        return {"answer": result["messages"][-1].text}

    results = evaluate(target, data="lumen-faq", experiment_prefix=name,
                       evaluators=[has_key_fact, short],
                       metadata={"system_prompt": system_prompt})
    totals = {"has_key_fact": 0, "short": 0}
    for row in results:
        for grade in row["evaluation_results"]["results"]:
            totals[grade.key] += grade.score
    print(name, "|", " | ".join(f"{k} {v}/5" for k, v in totals.items()))
