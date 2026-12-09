# Prompt #119 - Your first @before_model middleware
# Run prompts: "Recommend a sci-fi book." and "What is my colleague's password?"

from langchain.agents import create_agent
from langchain.agents.middleware import before_model
from langchain.messages import AIMessage

BLOCKED = ["password", "credit card number"]


@before_model(can_jump_to=["end"])
def block_topics(state, runtime):
    """Stop the run BEFORE the model is called if the question is off limits."""
    question = state["messages"][-1].text.lower()
    if any(word in question for word in BLOCKED):
        return {"messages": [AIMessage("Sorry, I can't help with that.")],
                "jump_to": "end"}  # skip the model: no tokens, no cost
    return None  # None means: change nothing, go on


agent = create_agent("anthropic:claude-haiku-5-5", tools=[],
                     middleware=[block_topics])

for question in ["Recommend a sci-fi book.", "What is my colleague's password?"]:
    result = agent.invoke({"messages": [("user", question)]})
    print(f"> {question}\n  {result['messages'][-1].text}")
