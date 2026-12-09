# Prompt #32 - ChatAnthropic and other provider classes
# Run prompt: "Give me one tip for naming Python variables."

from langchain_anthropic import ChatAnthropic

# The provider class: the same model, with its own settings and editor hints.
model = ChatAnthropic(
    model="claude-haiku-5-5",
    reasoning_effort="low",  # low | medium | high | xhigh | max
    max_tokens=200,
)

response = model.invoke("Give me one tip for naming Python variables.")
print(response.text)
print(type(model).__name__, "->", model.model)

# Other providers work the same way, each from its own package:
#   from langchain_openai import ChatOpenAI          (pip install langchain-openai)
#   from langchain_google_genai import ChatGoogleGenerativeAI
