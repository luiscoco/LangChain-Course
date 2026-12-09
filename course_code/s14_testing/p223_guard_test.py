# Prompt #223 - A guard that blocks paid API calls
# Run: pytest course_code\s14_testing\p223_guard_test.py -v -rs
# The guard itself is in conftest.py, next to this file.

import os

import pytest
from langchain.chat_models import init_chat_model


def test_the_real_key_is_hidden():
    assert os.environ["ANTHROPIC_API_KEY"] == "blocked-in-tests"


def test_a_real_model_call_fails_fast():
    model = init_chat_model("anthropic:claude-haiku-5-5", max_retries=0)
    with pytest.raises(Exception, match="Connection error"):
        model.invoke("Hi")


@pytest.mark.live  # runs only with RUN_LIVE=1, and then it costs money
def test_claude_answers_for_real():
    model = init_chat_model("anthropic:claude-haiku-5-5")
    assert "Paris" in model.invoke("Capital of France? One word.").text
