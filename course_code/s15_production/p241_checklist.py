# Prompt #241 - The production checklist
# A pre-flight check to run before every deployment.

import os
from pathlib import Path

from langchain.chat_models import init_chat_model

HERE = Path(__file__).parent


def pinned(path: Path) -> bool:
    lines = [line for line in path.read_text().splitlines() if line.strip()]
    return all("==" in line for line in lines)


def key_works() -> bool:
    """One tiny real call: a bad key fails here, not in production."""
    try:
        model = init_chat_model("anthropic:claude-haiku-5-5", max_tokens=5)
        model.invoke("Say OK.")
        return True
    except Exception:
        return False


CHECKS = [
    ("API key comes from the environment",
     bool(os.getenv("ANTHROPIC_API_KEY"))),
    ("The API key works (one tiny call)", key_works()),
    ("No .env file copied into the image",
     ".env" in (HERE / ".dockerignore").read_text()),
    ("Every package version is pinned",
     pinned(HERE / "requirements.txt")),
    ("Tracing is on (LANGSMITH_TRACING)",
     os.getenv("LANGSMITH_TRACING") == "true"),
    ("Conversations survive a restart (DATABASE_URL)",
     bool(os.getenv("DATABASE_URL"))),
    ("A /health endpoint exists",
     "/health" in (HERE / "p237_sse.py").read_text()),
]

for name, ok in CHECKS:
    print("[x]" if ok else "[ ]", name)
missing = sum(not ok for _, ok in CHECKS)
print("Ready to deploy!" if not missing else f"{missing} item(s) to fix first.")
