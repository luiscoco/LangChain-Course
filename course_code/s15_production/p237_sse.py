# Prompt #237 - Server-sent events
# Named events a web page can follow: tool calls, text, and the end.

from fastapi import FastAPI
from fastapi.sse import EventSourceResponse, ServerSentEvent
from pydantic import BaseModel

from lumen_app import build_agent

app = FastAPI(title="Lumen Books assistant")
agent = build_agent("anthropic:claude-haiku-5-5")


class ChatRequest(BaseModel):
    message: str


@app.post("/chat/events", response_class=EventSourceResponse)
async def chat_events(request: ChatRequest):
    async for chunk, metadata in agent.astream(
            {"messages": [("user", request.message)]}, stream_mode="messages"):
        if metadata["langgraph_node"] == "tools":  # a tool has finished
            yield ServerSentEvent(event="tool", data={"name": chunk.name})
        elif chunk.text:
            yield ServerSentEvent(event="token", data={"text": chunk.text})
    yield ServerSentEvent(event="done", data={})


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
