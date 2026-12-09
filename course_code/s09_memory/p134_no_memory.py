# Prompt #134 - Two invoke calls, no memory
# Run prompts: "Hi, I'm Ana." and then "What is my name?"

from langchain.agents import create_agent

agent = create_agent("anthropic:claude-haiku-5-5", tools=[])

first = agent.invoke({"messages": [("user", "Hi, I'm Ana.")]})
print("1:", first["messages"][-1].text)

second = agent.invoke({"messages": [("user", "What is my name?")]})
print("2:", second["messages"][-1].text)
print("messages the model saw in call 2:", len(second["messages"]) - 1)
