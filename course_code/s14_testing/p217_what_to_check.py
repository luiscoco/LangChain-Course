# Prompt #217 - What to test when the output changes
# Run prompt: "Write a one-line welcome for a new Lumen Books customer."

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")  # answers vary by default
question = "Write a one-line welcome for a new Lumen Books customer."
answers = [model.invoke(question).text for _ in range(3)]
for answer in answers:
    print("-", answer)

# Brittle: the exact words change on every run.
print("exact match:", answers[0] == answers[1] == answers[2])

# Robust: check what EVERY good answer has in common.
for answer in answers:
    checks = {
        "names the shop": "Lumen Books" in answer,
        "one line": "\n" not in answer.strip(),
        "short": len(answer) <= 120,
    }
    failed = [name for name, ok in checks.items() if not ok]
    print("PASS" if not failed else f"FAIL: {failed}")
