# Prompt #12 - Asking an AI assistant to explain LangChain code
# Run:  python course_code\s01_welcome\p012_code_explainer.py course_code\s01_welcome\p005_agent_loop.py
# Run prompt: "Explain this code:" followed by the contents of the file you pass.

import sys
from pathlib import Path

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")

TUTOR = (
    "You are a patient Python tutor. Explain LangChain code to a beginner "
    "in short, simple sentences, one block of code at a time. "
    "End with one question that checks understanding."
)

code = Path(sys.argv[1]).read_text(encoding="utf-8")
response = model.invoke([
    ("system", TUTOR),
    ("human", f"Explain this code:\n\n{code}"),
])
print(response.text)
