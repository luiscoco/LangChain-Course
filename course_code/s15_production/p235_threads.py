# Prompt #235 - One thread per user
# Each user gets their own conversation, kept by a checkpointer.

from fastapi import FastAPI
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel

from lumen_app import build_agent

app = FastAPI(title="Lumen Books assistant")
memory = InMemorySaver()  # production: PostgresSaver (Lecture 68)
agent = build_agent("anthropic:claude-haiku-5-5", checkpointer=memory)


class ChatRequest(BaseModel):
    user_id: str  # production: take it from the login, never trust the client
    message: str


@app.post("/chat")
async def chat(request: ChatRequest) -> dict:
    config = {"configurable": {"thread_id": request.user_id}}
    result = await agent.ainvoke(
        {"messages": [("user", request.message)]}, config)
    return {"answer": result["messages"][-1].text,
            "messages_in_thread": len(result["messages"])}


@app.delete("/chat/{user_id}")
async def forget(user_id: str) -> dict:
    await memory.adelete_thread(user_id)  # "start a new chat" button
    return {"deleted": user_id}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
