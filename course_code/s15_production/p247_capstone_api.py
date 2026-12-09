# Prompt #247 - Capstone API
# Start: python course_code\s15_production\p247_capstone_api.py

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from p244_requirements import ChatReply, ChatRequest, Decision, Settings
from p246_helpdesk_agent import ask, build_helpdesk, decide


def create_app(helpdesk=None) -> FastAPI:
    """helpdesk=None builds the real one at startup; tests pass a fake one."""
    state = {}

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        state["helpdesk"] = helpdesk or build_helpdesk(Settings.from_env())
        yield  # the server runs here

    app = FastAPI(title="Lumen Books help desk", lifespan=lifespan)

    @app.post("/chat")
    async def chat(request: ChatRequest) -> ChatReply:
        return await ask(state["helpdesk"], request.user_id, request.message)

    @app.post("/approvals/{user_id}")  # for staff only: add auth in production
    async def approve(user_id: str, decision: Decision) -> ChatReply:
        config = {"configurable": {"thread_id": user_id}}
        snapshot = await state["helpdesk"].aget_state(config)
        if not snapshot.interrupts:
            raise HTTPException(404, f"Nothing waits for approval for {user_id}")
        return await decide(state["helpdesk"], user_id, decision)

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
