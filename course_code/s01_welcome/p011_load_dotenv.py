# Prompt #11 - Loading API keys from a .env file
# Needs a .env file in your course folder with one line:  ANTHROPIC_API_KEY=sk-ant-...

import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()  # finds the .env file and loads its values into the environment

print("Key loaded:", os.getenv("ANTHROPIC_API_KEY") is not None)

# LangChain reads the key from the environment by itself: no key in the code.
model = init_chat_model("anthropic:claude-haiku-5-5", max_tokens=20)
print("Claude says:", model.invoke("Reply with exactly: .env works.").text)
