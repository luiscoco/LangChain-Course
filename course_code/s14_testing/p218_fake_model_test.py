# Prompt #218 - GenericFakeChatModel in pytest
# Run: pytest course_code\s14_testing\p218_fake_model_test.py -v

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from lumen_app import build_reply_chain


def test_chain_returns_the_model_text():
    model = GenericFakeChatModel(messages=iter([AIMessage("Happy reading!")]))
    chain = build_reply_chain(model)

    reply = chain.invoke({"message": "Thanks for the book!"})

    assert reply == "Happy reading!"


def test_chain_streams_word_by_word():
    model = GenericFakeChatModel(messages=iter([AIMessage("See you soon!")]))
    chain = build_reply_chain(model)

    chunks = list(chain.stream({"message": "Bye!"}))

    assert len(chunks) > 1
    assert "".join(chunks) == "See you soon!"


def test_prompt_has_the_shop_rules():  # no model at all
    chain = build_reply_chain(GenericFakeChatModel(messages=iter([])))
    prompt = chain.first  # the first step of the chain

    messages = prompt.invoke({"message": "Hello"}).to_messages()

    assert messages[0].type == "system"
    assert "Lumen Books" in messages[0].content
    assert messages[1].content == "Hello"
