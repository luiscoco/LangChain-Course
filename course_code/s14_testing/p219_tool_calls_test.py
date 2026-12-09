# Prompt #219 - Scripting tool calls in a fake model
# Run: pytest course_code\s14_testing\p219_tool_calls_test.py -v

import pytest
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from fakes import fake_model, tool_call
from lumen_app import Category, build_agent, check_stock


def test_plain_fake_cannot_take_tools():
    with pytest.raises(NotImplementedError):
        GenericFakeChatModel(messages=iter([])).bind_tools([check_stock])


def test_agent_calls_a_tool_then_answers():
    model = fake_model(
        tool_call("check_stock", title="Dune"),           # 1st call: a tool
        AIMessage("Yes! Dune is in stock at 18.90 EUR."),  # 2nd call: answer
    )
    agent = build_agent(model)

    result = agent.invoke({"messages": [("user", "Do you have Dune?")]})

    assert result["messages"][-1].text == "Yes! Dune is in stock at 18.90 EUR."
    assert result["messages"][2].content == "Dune: 3 in stock, 18.90 EUR"


def test_structured_output_with_a_fake():
    model = fake_model(tool_call("Category", team="returns"))
    classifier = model.with_structured_output(Category)

    category = classifier.invoke("My book arrived with a torn cover.")

    assert category == Category(team="returns")
