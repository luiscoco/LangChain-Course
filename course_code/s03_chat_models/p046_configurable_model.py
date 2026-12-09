# Prompt #46 - A configurable model chosen at run time
# Run prompt: "Name one planet. One word." on two models

from langchain.chat_models import init_chat_model

# The model name is a setting you can change on every call.
model = init_chat_model("anthropic:claude-sonnet-5-5",
                        configurable_fields=("model",))

question = "Name one planet. One word."
print("default ->", model.invoke(question).text)

for name in ["claude-sonnet-5-5", "claude-haiku-5-5"]:
    config = {"configurable": {"model": name}}
    print(name, "->", model.invoke(question, config=config).text)
