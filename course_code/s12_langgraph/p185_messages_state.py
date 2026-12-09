# Prompt #185 - add_messages and MessagesState
# A chatbot node, then add_messages by hand: it appends, or replaces by id.

from langchain.chat_models import init_chat_model
from langchain.messages import AIMessage, HumanMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.graph.message import add_messages

model = init_chat_model("anthropic:claude-haiku-5-5")


def chatbot(state: MessagesState) -> dict:
    return {"messages": [model.invoke(state["messages"])]}  # appended


builder = StateGraph(MessagesState)  # one key, "messages", with add_messages
builder.add_node(chatbot)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)
graph = builder.compile()

result = graph.invoke({"messages": [HumanMessage("Hi! I'm Ana.")]})
for message in result["messages"]:
    print(f"{message.type:5} {message.text}")

# A new message is appended; a message with a known id REPLACES the old one.
old = [HumanMessage("Hello", id="1"), AIMessage("Hi there!", id="2")]
new = [AIMessage("Hi Ana!", id="2"), HumanMessage("Bye", id="3")]
print([message.text for message in add_messages(old, new)])
