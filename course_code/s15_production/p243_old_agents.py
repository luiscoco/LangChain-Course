# Prompt #243 - From old agents to create_agent
# The same agent, written the 0.x way and the 1.x way.

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate

from lumen_app import check_stock

model = init_chat_model("anthropic:claude-haiku-5-5")
question = "Do you have Kindred?"

# BEFORE (0.x): a prompt with a scratchpad, an agent, and an executor
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a bookshop assistant."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),  # where the tool calls go
])
old_agent = create_tool_calling_agent(model, [check_stock], prompt)
executor = AgentExecutor(agent=old_agent, tools=[check_stock])
output = executor.invoke({"input": question})["output"]
if isinstance(output, list):  # with Claude, the old executor returns content blocks
    output = "".join(b["text"] for b in output if b["type"] == "text")
print("old:", output)

# AFTER (1.x): one function, a LangGraph graph inside
agent = create_agent(model, tools=[check_stock],
                     system_prompt="You are a bookshop assistant.")
result = agent.invoke({"messages": [("user", question)]})
print("new:", result["messages"][-1].text)
