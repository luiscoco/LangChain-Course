# Prompt #234 - A FastAPI endpoint that runs an agent
# Start: python course_code\s15_production\p234_fastapi_agent.py
# Then open http://127.0.0.1:8000/docs

from fastapi import FastAPI
from pydantic import BaseModel

from lumen_app import build_agent

app = FastAPI(title="Lumen Books assistant")
agent = build_agent("anthropic:claude-haiku-5-5")  # built once, at startup


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str


@app.post("/chat")
async def chat(request: ChatRequest) -> ChatResponse:
    result = await agent.ainvoke({"messages": [("user", request.message)]})
    return ChatResponse(answer=result["messages"][-1].text)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
