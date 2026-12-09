# Prompt #222 - Testing a graph node
# Run: pytest course_code\s14_testing\p222_graph_node_test.py -v

from fakes import fake_model, tool_call
from lumen_app import build_router, priority


def test_priority_node_alone():  # a node is a function: state in, update out
    update = priority({"message": "I want a refund, please.", "team": "orders"})
    assert update == {"priority": "high"}


def test_priority_normal():
    update = priority({"message": "Where is my parcel?", "team": "orders"})
    assert update == {"priority": "normal"}


def test_one_node_of_the_compiled_graph():
    graph = build_router(fake_model(tool_call("Category", team="orders")))

    update = graph.nodes["classify"].invoke({"message": "Where is my parcel?"})

    assert update == {"team": "orders"}


def test_the_whole_graph():
    graph = build_router(fake_model(tool_call("Category", team="returns")))

    result = graph.invoke({"message": "My book arrived with a torn cover."})

    assert result["team"] == "returns"
    assert result["priority"] == "high"
