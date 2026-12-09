# Prompt #96 - A web search tool
# Run prompt: "What is the latest version of the langchain package on PyPI?"

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")

# A built-in (server) tool: Anthropic runs the search, not your code.
# No extra package or key, but each search has a small extra cost.
web_search = {"type": "web_search_20250305", "name": "web_search", "max_uses": 2}
model_with_search = model.bind_tools([web_search])

response = model_with_search.invoke(
    "What is the latest version of the langchain package on PyPI? One sentence.")

print(response.text)
# The search happened inside the same message:
print([block["type"] for block in response.content_blocks])
