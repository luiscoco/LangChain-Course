# Prompt #128 - ModelFallbackMiddleware
# Run prompt: "Say hello in Italian."

from langchain.agents import create_agent
from langchain.agents.middleware import ModelFallbackMiddleware
from langchain.chat_models import init_chat_model

# This model name does not exist: every call to it fails.
primary = init_chat_model("anthropic:claude-no-such-model", max_retries=0)

agent = create_agent(
    primary, tools=[],
    # Tried in order when the model call fails:
    middleware=[ModelFallbackMiddleware("anthropic:claude-haiku-5-5")],
)

result = agent.invoke({"messages": [("user", "Say hello in Italian.")]})
answer = result["messages"][-1]
print(answer.text)
print("answered by:", answer.response_metadata.get("model_name"))
