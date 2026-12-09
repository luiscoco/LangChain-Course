"""Writes 'Learn LangChain in 250 Prompts.docx': the 250 prompts to send to Claude, section by section.

It reuses the Word parts (styles, theme, settings) of the finished Pydantic AI prompts document, so both
courses look the same, and fills in the LangChain sections from prompts.json, the section goals from
_course_doc/course_content.ps1, and the "(no API key)" marks from content/s*.json.

Run:  .venv\\Scripts\\python.exe infographics\\prompts\\build_prompts_doc.py
"""
import json
import re
import zipfile
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
TEMPLATE = ROOT.parent / "Pydantic AI DONE!" / "Learn Pydantic AI in 250 Prompts.docx"
DST = ROOT / "Learn LangChain in 250 Prompts.docx"
TITLE = "Learn LangChain in 250 Prompts"
AUTHOR = "@luis coco enriquez"
MONTHS = "ene feb mar abr may jun jul ago sep oct nov dic".split()

FONT = ('<w:rFonts w:ascii="Times New Roman" w:eastAsia="Times New Roman" w:hAnsi="Times New Roman" '
        'w:cs="Times New Roman"/>')
CODE_FONT = '<w:rFonts w:ascii="Courier New" w:eastAsia="Times New Roman" w:hAnsi="Courier New" w:cs="Courier New"/>'
LANG = '<w:kern w:val="0"/><w:lang w:val="en-US" w:eastAsia="es-ES"/>'
SPACING = '<w:spacing w:before="100" w:beforeAutospacing="1" w:after="100" w:afterAutospacing="1" w:line="240" w:lineRule="auto"/>'


def run(text: str, bold=False, italic=False, code=False, size=None) -> str:
    props = (CODE_FONT if code else FONT) + ("<w:b/><w:bCs/>" if bold else "") + ("<w:i/><w:iCs/>" if italic else "")
    if code:
        size = size or 20
    if size:
        props += f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    return f'<w:r><w:rPr>{props}{LANG}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def rich(text: str) -> str:
    """`code` becomes Courier New; everything else plain."""
    return "".join(run(part, code=(i % 2 == 1)) for i, part in enumerate(text.split("`")) if part)


def para(runs: str, ppr: str = "") -> str:
    return f"<w:p><w:pPr>{ppr}{SPACING}</w:pPr>{runs}</w:p>"


def heading(text: str, level: int, size: int) -> str:
    return para(run(text, bold=True, size=size), f'<w:keepNext/><w:outlineLvl w:val="{level}"/>')


def section_goals() -> dict:
    src = (ROOT / "_course_doc" / "course_content.ps1").read_text(encoding="utf-8-sig")
    return {t: g for t, g in re.findall(r"title = '((?:[^']|'')*)'; goal = '((?:[^']|'')*)'", src)}


def main():
    data = json.loads((HERE / "prompts.json").read_text(encoding="utf-8-sig"))
    nokey = {c["n"] for f in sorted((HERE / "content").glob("s*.json"))
             for c in json.loads(f.read_text(encoding="utf-8")) if c.get("nokey")}
    goals = section_goals()
    prompts = sorted(data["prompts"], key=lambda p: int(p["n"]))
    assert [int(p["n"]) for p in prompts] == list(range(1, 251))

    today = date.today()
    body = [
        para(run(TITLE, bold=True, size=48), '<w:outlineLvl w:val="0"/>'),
        para(run(f"{today.day} {MONTHS[today.month - 1]} {today.year} · {AUTHOR}")),
        heading("How to use this path", 1, 36),
        para(run("Send the 250 prompts to Claude one at a time, in order, and run every code snippet before "
                 "moving on. The 15 sections follow the course lectures: each prompt builds on the ones before "
                 "it, and the prompts that start with \"Project\" join several steps into one small app."),
             '<w:jc w:val="both"/>'),
    ]
    for item in ["Copy one prompt into a chat with Claude.",
                 "Type out the code yourself instead of pasting it, then run it.",
                 "Change one thing in the snippet and predict what happens before you run it again.",
                 "Tick the prompt off, and keep your project files: later prompts import them."]:
        body.append(para(run("• " + item), '<w:ind w:left="720" w:hanging="360"/>'))
    body.append(para(
        run("Tip: add \"Explain like I'm new to Python\" to any prompt that feels too fast, or \"Give me a harder "
            "exercise\" to one that feels too slow. Prompts marked ") + run("(no API key)", italic=True)
        + run(" run without a Claude key: they use ") + run("GenericFakeChatModel", code=True)
        + run(", local embeddings with Ollama, or no model at all, so they cost nothing.")))

    for s in data["sections"]:
        n = int(s["n"])
        mine = [p for p in prompts if int(p["section"]) == n]
        first, last = int(mine[0]["n"]), int(mine[-1]["n"])
        body.append(heading(f"Section {n}: {s['name']} ({first}–{last})", 1, 36))
        goal = goals.get(s["name"])
        if goal:
            body.append(para(run(goal.replace("''", "'"), italic=True)))
        for p in mine:
            k = int(p["n"])
            runs = run(f"{k}.", bold=True) + run(" ") + rich(p["learn"])
            if k in nokey:
                runs += run(" ") + run("(no API key)", italic=True)
            body.append(para(runs, '<w:ind w:left="720" w:hanging="360"/>'))

    with zipfile.ZipFile(TEMPLATE) as z:
        parts = {name: z.read(name) for name in z.namelist()}
    doc = parts["word/document.xml"].decode("utf-8")
    start = doc.index("<w:body>") + len("<w:body>")
    sect = doc[doc.index("<w:sectPr"):]
    parts["word/document.xml"] = (doc[:start] + "".join(body) + sect).encode("utf-8")
    core = parts["docProps/core.xml"].decode("utf-8")
    core = re.sub(r"<dc:title>.*?</dc:title>", f"<dc:title>{TITLE}</dc:title>", core)
    core = re.sub(r"Pydantic AI", "LangChain", core)
    parts["docProps/core.xml"] = core.encode("utf-8")

    with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as z:
        for name, blob in parts.items():
            z.writestr(name, blob)
    print(f"{len(data['sections'])} sections, {len(prompts)} prompts ({len(nokey)} without an API key) -> {DST.name}")


if __name__ == "__main__":
    main()
