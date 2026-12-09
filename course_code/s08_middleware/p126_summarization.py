# Prompt #126 - SummarizationMiddleware
# Run prompt: a 10-message conversation about a trip, then "What did we decide?"

from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware

conversation = [
    ("user", "I want to visit Japan in April."),
    ("assistant", "April is cherry-blossom season. How many days?"),
    ("user", "10 days, with my partner."),
    ("assistant", "Tokyo, Kyoto and Osaka fit well in 10 days."),
    ("user", "We don't like big crowds."),
    ("assistant", "Then add Kanazawa: quieter, with a famous garden."),
    ("user", "Budget is about 4,000 euros for both."),
    ("assistant", "That works with mid-range hotels and a rail pass."),
    ("user", "OK: Tokyo, Kyoto, Kanazawa. No Osaka."),
    ("assistant", "Noted: Tokyo, Kyoto and Kanazawa, 10 days, April."),
    ("user", "What did we decide? One sentence."),
]

agent = create_agent(
    "anthropic:claude-haiku-5-5", tools=[],
    middleware=[SummarizationMiddleware(
        model="anthropic:claude-haiku-5-5",  # a cheap model writes the summary
        trigger=("messages", 8),             # summarize at 8+ messages
        keep=("messages", 2),                # keep the last 2 as they are
    )],
)

result = agent.invoke({"messages": conversation})
messages = result["messages"]
print(f"messages: {len(conversation)} in, {len(messages)} after the run")
print("first message now:", messages[0].text[:70], "...")
print("answer:", messages[-1].text)
