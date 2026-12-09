# Prompt #10 - An API key as an environment variable
# Run it after: $env:ANTHROPIC_API_KEY = "sk-ant-..."

import os

from langchain.chat_models import init_chat_model

key = os.environ.get("ANTHROPIC_API_KEY")
if not key:
    raise SystemExit("ANTHROPIC_API_KEY is NOT set in this terminal.")

# Never print the whole key: show only the start and the end.
print("ANTHROPIC_API_KEY is set:", key[:7] + "..." + key[-4:])

# The real test is one tiny call. A wrong key fails here (AuthenticationError).
model = init_chat_model("anthropic:claude-haiku-5-5", max_tokens=20)
print("Claude says:", model.invoke("Reply with exactly: Key accepted.").text)
