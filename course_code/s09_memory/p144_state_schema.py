# Prompt #144 - state_schema
# Run prompts: "What should I read next?" (with a reading list in the state),
#              then "Which of my books is the oldest?" (without sending it again)

from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import ModelRequest, dynamic_prompt
from langgraph.checkpoint.memory import InMemorySaver


class ReaderState(AgentState):  # messages + your own keys
    reading_list: list[str]


@dynamic_prompt
def with_reading_list(request: ModelRequest) -> str:
    books = request.state.get("reading_list", [])
    return ("You are a book advisor. Be brief. "
            f"The user's reading list: {', '.join(books) or 'empty'}.")


agent = create_agent("anthropic:claude-haiku-5-5", tools=[],
                     state_schema=ReaderState, middleware=[with_reading_list],
                     checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "user-ana"}}

result = agent.invoke({"messages": [("user", "What should I read next?")],
                       "reading_list": ["Dune", "Foundation"]}, config)
print("1:", result["messages"][-1].text)

# No reading_list this time: it was saved in the thread with the messages.
result = agent.invoke({"messages": [
    ("user", "Which of my books is the oldest?")]}, config)
print("2:", result["messages"][-1].text)
print("saved:", agent.get_state(config).values["reading_list"])
