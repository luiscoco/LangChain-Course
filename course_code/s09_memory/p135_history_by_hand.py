# Prompt #135 - Passing history by hand
# Run prompts: "Hi, I'm Ana." and then "What is my name?"

from langchain.agents import create_agent

agent = create_agent("anthropic:claude-haiku-5-5", tools=[])
messages = []  # the whole conversation, kept by YOU

for question in ["Hi, I'm Ana.", "What is my name?"]:
    messages.append(("user", question))
    result = agent.invoke({"messages": messages})  # send everything
    messages = result["messages"]  # everything, plus the new answer
    print(f"> {question}\n  {messages[-1].text}")

print("messages kept:", len(messages))
