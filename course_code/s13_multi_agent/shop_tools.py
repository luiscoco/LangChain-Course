"""Lumen Books tools shared by the Section 13 files (fake data, no API)."""
from langchain.tools import tool

BOOKS = {"dune": ("Dune", "Frank Herbert", {"Madrid": 2, "Valencia": 1}, 18.90),
         "emma": ("Emma", "Jane Austen", {}, 9.50),
         "kindred": ("Kindred", "Octavia E. Butler", {"Madrid": 5}, 14.00)}
ORDERS = {"1042": "shipped on 2 December, arrives on Friday",
          "1043": "being packed, ships tomorrow"}


@tool
def search_books(title: str) -> str:
    """Search the Lumen Books catalogue by title: author, stock and price."""
    book = BOOKS.get(title.strip().lower())
    if book is None:
        return f"'{title}' is not in the catalogue."
    name, author, stock, price = book
    shops = ", ".join(f"{shop}: {n}" for shop, n in stock.items()) or "none"
    return f"{name} by {author}, {price:.2f} EUR. In stock: {shops}."


@tool
def order_status(order_id: str) -> str:
    """Get the status of a Lumen Books order by its number."""
    return ORDERS.get(order_id.strip("# "), "order not found")
