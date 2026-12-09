# Prompt #233 - Evaluating an agent trajectory
# Not only the final answer: did the agent call the right tools?

from langchain_core.messages import AIMessage
from langsmith import evaluate

from lumen_app import build_agent

agent = build_agent("anthropic:claude-haiku-5-5")


def target(inputs: dict) -> dict:
    result = agent.invoke({"messages": [("user", inputs["question"])]})
    tools = [call["name"] for m in result["messages"]
             if isinstance(m, AIMessage) for call in m.tool_calls]
    return {"answer": result["messages"][-1].text, "tools": tools}


def right_tools(outputs: dict, reference_outputs: dict) -> dict:
    """The same tools as the reference, in any order, nothing missing or extra."""
    used, expected = set(outputs["tools"]), set(reference_outputs["tools"])
    comment = f"used {sorted(used)}, expected {sorted(expected)}"
    return {"key": "right_tools", "score": used == expected, "comment": comment}


def no_repeats(outputs: dict) -> bool:
    """Calling the same tool twice wastes time and money."""
    return len(outputs["tools"]) == len(set(outputs["tools"]))


results = evaluate(target, data="lumen-faq", evaluators=[right_tools, no_repeats],
                   experiment_prefix="trajectory")
for row in results:
    grades = {g.key: g for g in row["evaluation_results"]["results"]}
    ok = grades["right_tools"].score and grades["no_repeats"].score
    print("PASS" if ok else "FAIL", row["example"].inputs["question"])
    if not ok:
        print("    ", grades["right_tools"].comment)
