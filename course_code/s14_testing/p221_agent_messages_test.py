# Prompt #221 - Asserting on agent messages
# Run: pytest course_code\s14_testing\p221_agent_messages_test.py -v

from langchain_core.messages import AIMessage, ToolMessage

from fakes import fake_model, tool_call
from lumen_app import build_agent


def run_agent(question: str, *replies: AIMessage) -> list:
    agent = build_agent(fake_model(*replies))
    return agent.invoke({"messages": [("user", question)]})["messages"]


def tools_called(messages: list) -> list[str]:
    return [call["name"] for m in messages if isinstance(m, AIMessage)
            for call in m.tool_calls]


def test_two_tools_then_an_answer():
    messages = run_agent(
        "Is Emma in stock? And where is order 1042?",
        tool_call("check_stock", title="Emma"),
        tool_call("order_status", order_id="1042"),
        AIMessage("Emma is sold out. Order 1042 arrives on Friday."))

    assert tools_called(messages) == ["check_stock", "order_status"]
    results = [m.content for m in messages if isinstance(m, ToolMessage)]
    assert results == ["Emma: 0 in stock, 9.50 EUR",
                       "shipped on 2 December, arrives on Friday"]
    assert "Friday" in messages[-1].text
    assert len(messages) == 6  # question, call, result, call, result, answer


def test_wrong_tool_name_becomes_an_error_message():
    messages = run_agent(
        "Refund order 1042.",
        tool_call("refund_order", order_id="1042"),  # the agent has no such tool
        AIMessage("Sorry, I can't do refunds. A colleague will help you."))

    error = next(m for m in messages if isinstance(m, ToolMessage))
    assert error.status == "error"
    assert "refund_order" in error.content
    assert "can't do refunds" in messages[-1].text
