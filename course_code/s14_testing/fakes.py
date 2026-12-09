"""Fake chat models for tests: no API key, no cost, the same answer every time."""
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage


class FakeToolModel(GenericFakeChatModel):
    """GenericFakeChatModel that also accepts tools, so create_agent and
    with_structured_output can use it. It plays back the replies you give it."""

    def bind_tools(self, tools, **kwargs):
        return self  # the scripted replies already contain the tool calls


def fake_model(*replies: AIMessage) -> FakeToolModel:
    """A fake model that answers with these replies, one per call."""
    return FakeToolModel(messages=iter(replies))


def tool_call(name: str, **args) -> AIMessage:
    """A model reply that calls one tool (or fills one schema) with these args."""
    return AIMessage(content="", tool_calls=[
        {"name": name, "args": args, "id": f"call_{name}"}])
