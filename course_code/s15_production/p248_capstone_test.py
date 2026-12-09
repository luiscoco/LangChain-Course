# Prompt #248 - Capstone tests with fake models
# Run (in this folder): pytest p248_capstone_test.py -v

from fastapi.testclient import TestClient
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from p244_requirements import Settings
from p245_rag_tools import build_tools
from p246_helpdesk_agent import build_helpdesk
from p247_capstone_api import create_app


class FakeToolModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def call(name: str, **args) -> AIMessage:
    return AIMessage("", tool_calls=[{"name": name, "args": args, "id": name}])


def client_with(*replies) -> TestClient:
    helpdesk = build_helpdesk(Settings(), FakeToolModel(messages=iter(replies)),
                              embeddings=DeterministicFakeEmbedding(size=64))
    return TestClient(create_app(helpdesk))


def test_answer_with_sources():
    with client_with(call("search_docs", query="opening hours Sunday"),
                     AIMessage("On Sunday we open 10:00 to 14:00.")) as client:
        reply = client.post("/chat", json={"user_id": "ana",
                                           "message": "Open on Sunday?"}).json()
    assert reply["answer"] == "On Sunday we open 10:00 to 14:00."
    assert reply["sources"]  # the search returned real pages
    assert reply["waiting_for"] is None


def test_refund_waits_then_runs_when_approved():
    with client_with(call("refund_order", order_id="1042", reason="damaged"),
                     AIMessage("Done: 18.90 EUR is on its way.")) as client:
        first = client.post("/chat", json={"user_id": "ana",
                                           "message": "Refund 1042"}).json()
        assert first["waiting_for"]["tool"] == "refund_order"
        assert first["answer"] is None
        second = client.post("/approvals/ana", json={"approve": True}).json()
    assert second["answer"] == "Done: 18.90 EUR is on its way."


def test_refund_above_limit_is_refused_by_code():
    tools = build_tools(Settings(), store=None)  # no search needed here
    refund = next(t for t in tools if t.name == "refund_order")
    result = refund.invoke({"order_id": "1050", "reason": "damaged"})
    assert result.startswith("Not refunded")


def test_bad_request_is_rejected():
    with client_with() as client:
        response = client.post("/chat", json={"user_id": "", "message": "Hi"})
    assert response.status_code == 422


def test_no_approval_waiting_gives_404():
    with client_with() as client:
        response = client.post("/approvals/leo", json={"approve": True})
    assert response.status_code == 404
