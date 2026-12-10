# Prompt #246 - Capstone agent with memory and approval
# Run prompt: "I bought Dune last week (order 1042) and it's unread.
#              I'd like to return it. Please refund it."

import asyncio

from langchain.agents import create_agent
from langchain.agents.middleware import (HumanInTheLoopMiddleware,
                                         ModelCallLimitMiddleware)
from langchain_core.messages import ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from p244_requirements import Approval, ChatReply, Decision, Settings
from p245_rag_tools import build_store, build_tools

SYSTEM_PROMPT = """You are the help desk of Lumen Books, a bookshop in Madrid.
Answer only from what the tools return; if they don't say, say you don't know.
Before a refund, check the order and the returns policy.
Answer in one to three short sentences."""


def build_helpdesk(settings: Settings, model=None, embeddings=None,
                   checkpointer=None):
    store = build_store(settings, embeddings)
    return create_agent(
        model or settings.model, tools=build_tools(settings, store),
        system_prompt=SYSTEM_PROMPT,
        middleware=[
            HumanInTheLoopMiddleware(interrupt_on={"refund_order": {
                "allowed_decisions": ["approve", "reject"]}}),
            ModelCallLimitMiddleware(run_limit=settings.model_call_limit,
                                     exit_behavior="end")],
        checkpointer=checkpointer or InMemorySaver())


def to_reply(result: dict) -> ChatReply:
    """Turn the agent's result into the API's reply."""
    if "__interrupt__" in result:
        request = result["__interrupt__"][0].value["action_requests"][0]
        return ChatReply(waiting_for=Approval(tool=request["name"],
                                              args=request["args"]))
    messages = result["messages"]
    start = max(i for i, m in enumerate(messages) if m.type == "human")
    sources = {source for m in messages[start:]  # only this turn's searches
               if isinstance(m, ToolMessage) and m.artifact
               for source in m.artifact}
    return ChatReply(answer=messages[-1].text, sources=sorted(sources))


async def ask(helpdesk, user_id: str, message: str) -> ChatReply:
    config = {"configurable": {"thread_id": user_id}}
    result = await helpdesk.ainvoke({"messages": [("user", message)]}, config)
    return to_reply(result)


async def decide(helpdesk, user_id: str, decision: Decision) -> ChatReply:
    config = {"configurable": {"thread_id": user_id}}
    answer = ({"type": "approve"} if decision.approve
              else {"type": "reject", "message": decision.note})
    result = await helpdesk.ainvoke(
        Command(resume={"decisions": [answer]}), config)
    return to_reply(result)


async def main():
    helpdesk = build_helpdesk(Settings.from_env())
    reply = await ask(helpdesk, "ana", "I bought Dune last week (order 1042) "
                                       "and it's unread. I'd like to return "
                                       "it. Please refund it.")
    print("waiting for:", reply.waiting_for)
    reply = await decide(helpdesk, "ana", Decision(approve=True))
    print(reply.answer, reply.sources)
    reply = await ask(helpdesk, "ana", "Thanks! Which order was that again?")
    print(reply.answer)


if __name__ == "__main__":
    asyncio.run(main())
