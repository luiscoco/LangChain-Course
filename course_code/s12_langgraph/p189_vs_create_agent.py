# Prompt #189 - Comparing with create_agent
# The same tools and question: your graph from #188, and create_agent.

from langchain.agents import create_agent

from p188_agent_from_scratch import QUESTION, graph, tools

agent = create_agent("anthropic:claude-haiku-5-5", tools=tools)

for name, app in [("from scratch", graph), ("create_agent", agent)]:
    nodes = [node for node in app.get_graph().nodes if node[0] != "_"]
    result = app.invoke({"messages": [("user", QUESTION)]})
    print(f"{name}: nodes {nodes}, {len(result['messages'])} messages")
    print(f"  {result['messages'][-1].text}")
