# Prompt #136 - InMemorySaver and thread_id
# Run prompts: "Hi, I'm Ana." and then "What is my name?"

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent("anthropic:claude-haiku-5-5", tools=[],
                     checkpointer=InMemorySaver())  # saves every step
config = {"configurable": {"thread_id": "ana-1"}}  # which conversation

for question in ["Hi, I'm Ana.", "What is my name?"]:
    # Send only the NEW message: the checkpointer adds the history.
    result = agent.invoke({"messages": [("user", question)]}, config)
    print(f"> {question}\n  {result['messages'][-1].text}")

state = agent.get_state(config)  # what is saved for this thread
print("saved in thread ana-1:", len(state.values["messages"]), "messages")
