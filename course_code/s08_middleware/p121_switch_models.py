# Prompt #121 - @wrap_model_call to switch models
# Run prompts: "Hi!" and a long question with a 350-word text

from langchain.agents import create_agent
from langchain.agents.middleware import wrap_model_call
from langchain.chat_models import init_chat_model

small = init_chat_model("anthropic:claude-haiku-5-5")   # fast and cheap
large = init_chat_model("anthropic:claude-sonnet-5-5")  # stronger


@wrap_model_call
def pick_model(request, handler):
    """Wraps the model call: choose the model, then call it with handler()."""
    words = sum(len(m.text.split()) for m in request.messages)
    model = large if words > 100 else small
    print(f"  {words} words -> {model.model}")
    return handler(request.override(model=model))


agent = create_agent(small, tools=[], middleware=[pick_model])

long_text = "LangChain agents call tools in a loop. " * 50  # 350 words
for question in ["Hi!", f"Summarize this in one sentence: {long_text}"]:
    answer = agent.invoke({"messages": [("user", question)]})["messages"][-1].text
    print("  answer:", answer)
