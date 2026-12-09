# Prompt #236 - StreamingResponse with astream
# The answer arrives word by word, while the model writes it.

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from lumen_app import build_agent

app = FastAPI(title="Lumen Books assistant")
agent = build_agent("anthropic:claude-haiku-5-5")


class ChatRequest(BaseModel):
    message: str


async def answer_text(message: str):
    """Yields the model's text as it arrives, and skips the tool calls."""
    async for chunk, metadata in agent.astream(
            {"messages": [("user", message)]}, stream_mode="messages"):
        if metadata["langgraph_node"] == "model" and chunk.text:
            yield chunk.text


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest) -> StreamingResponse:
    return StreamingResponse(answer_text(request.message),
                             media_type="text/plain")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
