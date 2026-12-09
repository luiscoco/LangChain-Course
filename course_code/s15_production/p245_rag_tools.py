# Prompt #245 - Capstone RAG and tools
# Search the shop's pages, check stock and orders, and refund (with limits).

from langchain.embeddings import init_embeddings
from langchain.tools import tool
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from p244_requirements import Settings

STOCK = {"dune": ("Dune", 3, 18.90), "emma": ("Emma", 0, 9.50),
         "kindred": ("Kindred", 5, 14.00)}
ORDERS = {"1042": ("Dune", 18.90, "delivered on 4 December"),
          "1043": ("Kindred", 14.00, "being packed, ships tomorrow"),
          "1050": ("Atlas of Rare Birds", 65.00, "delivered on 1 December")}


def build_store(settings: Settings, embeddings=None) -> InMemoryVectorStore:
    """Index the customer pages (the .txt files) once, at startup."""
    docs = [Document(path.read_text(encoding="utf-8"),
                     metadata={"source": path.name})
            for path in sorted(settings.docs_dir.glob("*.txt"))]
    splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=50)
    embeddings = embeddings or init_embeddings(settings.embeddings)
    store = InMemoryVectorStore(embeddings)
    store.add_documents(splitter.split_documents(docs))
    return store


def build_tools(settings: Settings, store: InMemoryVectorStore) -> list:
    @tool(response_format="content_and_artifact")
    def search_docs(query: str):
        """Search Lumen Books' pages: returns, shipping, opening hours, the
        Lumen Club. Use it for every question about the shop's rules."""
        docs = store.similarity_search(query, k=3)
        text = "\n\n".join(f"[{d.metadata['source']}] {d.page_content}"
                           for d in docs)
        return text, [d.metadata["source"] for d in docs]  # artifact: sources

    @tool
    def check_stock(title: str) -> str:
        """Check whether a book is in stock, and its price."""
        book = STOCK.get(title.strip().lower())
        if book is None:
            return f"'{title}' is not in our catalogue."
        return f"{book[0]}: {book[1]} in stock, {book[2]:.2f} EUR"

    @tool
    def order_status(order_id: str) -> str:
        """Get a customer's order: the book, the price and the status."""
        order = ORDERS.get(order_id.strip("# "))
        if order is None:
            return "order not found"
        return f"Order {order_id}: {order[0]}, {order[1]:.2f} EUR, {order[2]}"

    @tool
    def refund_order(order_id: str, reason: str) -> str:
        """Refund an order in full. Staff must approve it before it runs."""
        order = ORDERS.get(order_id.strip("# "))
        if order is None:
            return "order not found"
        if order[1] > settings.max_refund_eur:  # a hard rule, in code
            return (f"Not refunded: {order[1]:.2f} EUR is above the "
                    f"{settings.max_refund_eur:.0f} EUR limit. The shop manager "
                    "will contact the customer.")
        return f"Refunded {order[1]:.2f} EUR for {order[0]} ({reason})."

    return [search_docs, check_stock, order_status, refund_order]


if __name__ == "__main__":
    settings = Settings.from_env()
    tools = {t.name: t for t in build_tools(settings, build_store(settings))}
    found = tools["search_docs"].invoke({"query": "return a book within 30 days"})
    print(found.splitlines()[0][:78])
    print(tools["order_status"].invoke({"order_id": "1050"}))
    print(tools["refund_order"].invoke({"order_id": "1050", "reason": "damaged"}))
