# Prompt #220 - Testing tools as plain functions
# Run: pytest course_code\s14_testing\p220_tools_test.py -v

import pytest
from pydantic import ValidationError

from lumen_app import check_stock, order_status


def test_book_in_stock():
    assert check_stock.invoke({"title": "Dune"}) == "Dune: 3 in stock, 18.90 EUR"


@pytest.mark.parametrize("title", ["dune", "  DUNE ", "Dune"])
def test_title_ignores_case_and_spaces(title):
    assert check_stock.invoke({"title": title}).startswith("Dune:")


def test_unknown_title():
    assert "not in our catalogue" in check_stock.invoke({"title": "Ulysses"})


def test_order_number_with_hash():
    assert order_status.invoke({"order_id": "#1042"}).startswith("shipped")


def test_missing_argument_is_rejected():
    with pytest.raises(ValidationError):
        check_stock.invoke({})


def test_what_the_model_sees():  # name, arguments and description
    assert check_stock.name == "check_stock"
    assert list(check_stock.args) == ["title"]
    assert "in stock" in check_stock.description
