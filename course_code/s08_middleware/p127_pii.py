# Prompt #127 - PIIMiddleware
# Run prompt: "I'm ana.ruiz@example.com, card 4111 1111 1111 1111.
#              Phone +34 600 123 456. Is my order on its way?"

from langchain.agents import create_agent
from langchain.agents.middleware import PIIMiddleware
from langchain.agents.middleware.pii import PIIDetectionError

agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[],
    middleware=[
        PIIMiddleware("email", strategy="redact"),       # -> [REDACTED_EMAIL]
        PIIMiddleware("credit_card", strategy="mask"),   # -> **** **** **** 1111
        PIIMiddleware("phone", detector=r"\+\d{2}( ?\d){9}",  # your own regex
                      strategy="redact"),
    ],
)

message = ("I'm ana.ruiz@example.com, card 4111 1111 1111 1111. "
           "Phone +34 600 123 456. Is my order on its way?")
result = agent.invoke({"messages": [("user", message)]})
print("model saw:", result["messages"][0].text)  # replaced BEFORE the model call
print("answer:   ", result["messages"][-1].text)

# "block" stops the run instead:
strict = create_agent("anthropic:claude-haiku-5-5", tools=[],
                      middleware=[PIIMiddleware("credit_card", strategy="block")])
try:
    strict.invoke({"messages": [("user", "My card is 4111 1111 1111 1111")]})
except PIIDetectionError as error:
    print("blocked:  ", error)
