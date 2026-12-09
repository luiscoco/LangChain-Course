# Prompt #152 - Loading text, PDF and web pages
# pip install pypdf beautifulsoup4, then run this file.

from pathlib import Path

import httpx
from bs4 import BeautifulSoup
from langchain.chat_models import init_chat_model
from langchain_core.documents import Document
from pypdf import PdfReader

DATA = Path(__file__).parent.parent / "data" / "lumen"


def load_text(path: Path) -> Document:
    return Document(path.read_text(encoding="utf-8"),
                    metadata={"source": path.name})


def load_pdf(path: Path) -> list[Document]:
    """One Document per page, so we can cite the page later."""
    reader = PdfReader(path)
    return [Document(page.extract_text(),
                     metadata={"source": path.name, "page": number})
            for number, page in enumerate(reader.pages, start=1)]


def load_web(url: str) -> Document:
    response = httpx.get(url, headers={"User-Agent": "course-demo/1.0"},
                         follow_redirects=True, timeout=20)
    soup = BeautifulSoup(response.text, "html.parser")
    main = soup.find("main") or soup  # the article, without menus if possible
    return Document(main.get_text(" ", strip=True),
                    metadata={"source": url, "title": soup.title.get_text()})


text = load_text(DATA / "returns.txt")
print(f"{text.metadata['source']}: {len(text.page_content)} characters")

pages = load_pdf(DATA / "handbook.pdf")
print(f"handbook.pdf: {len(pages)} pages, page 2 starts with "
      f"{pages[1].page_content.splitlines()[0]!r}")

web = load_web("https://en.wikipedia.org/wiki/Retrieval-augmented_generation")
print(f"web: {web.metadata['title']!r}, {len(web.page_content)} characters")

# Loaded text is ready for a model. Keep it short: every character costs tokens.
model = init_chat_model("anthropic:claude-haiku-5-5")
summary = model.invoke("In one sentence, what is this page about?\n\n"
                       + web.page_content[:3000])
print("model:", summary.text)
