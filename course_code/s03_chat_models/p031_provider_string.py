# Prompt #31 - The "provider:model" string
# No API key needed: creating a model does not call it.

from langchain.chat_models import init_chat_model

# Three ways to say the same thing:
a = init_chat_model("anthropic:claude-haiku-5-5")
b = init_chat_model("claude-haiku-5-5", model_provider="anthropic")
c = init_chat_model("claude-haiku-5-5")  # "claude-..." -> provider inferred

for model in (a, b, c):
    print(type(model).__name__, "->", model.model)

# Two mistakes you will make once:
for name in ["antropic:claude-haiku-5-5", "openai:gpt-4.1-mini"]:
    try:
        init_chat_model(name)
    except (ValueError, ImportError) as error:
        print(type(error).__name__, "->", str(error).split(". ")[0])
