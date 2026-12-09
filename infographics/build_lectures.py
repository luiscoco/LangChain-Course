"""Builds infographics/lectureNN_infographic.html from lecture_content.py. Render them with render.ps1.

Run:  .venv\\Scripts\\python.exe infographics\\build_lectures.py [first [last]]
Then: pwsh -File infographics\\render.ps1        (PNG files, used by _course_doc\\build_course.ps1)

Content schema (one dict per lecture in lecture_content.LECTURES):
  n, section, title, hook (**bold** and `code` allowed), badges: [str]
  blocks: [ {title, prompt?: int, panes?: [pane], visual?: {...}, callout?: {type, title, text}} ]
      pane    = {"code": str, "label"?: str} | {"out": str}   (out lines starting "+" are green, "!" red)
      ratio   = "1.15fr 1fr" (optional grid for the panes)
      visual  = {"type": "flow", "steps": [{k, v, p}], "sep"?: "→"}
              | {"type": "cards", "cols": 2-5, "items": [{tag?, h?, p, icon?, sn?}]}
              | {"type": "table", "head": [...], "rows": [[...]]}
              | {"type": "compare", "mode"?: "neutral", "left": {h, items}, "right": {h, items}}
              | {"type": "method", "stats": str}      (Lecture 1)
              | {"type": "road", "stops": [{dot, ico, p}]}
  takeaways: [4 str]
  run: {"note": str, "items": [(label, command)]}    (command: use \\n to break the line)
  tryit: str
"""
import html
import keyword
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lecture_content import LECTURES  # noqa: E402

HERE = Path(__file__).parent
BRAND = "LangChain Masterclass"
COLORS = ["c-slate", "c-blue", "c-purple", "c-teal", "c-green"]
LEGAL = ("LangChain and the LangChain logo are trademarks of LangChain, Inc. "
         "This course is independent and not endorsed by LangChain, Inc.")


def inline(text: str) -> str:
    codes = []

    def stash(m):
        codes.append(f'<code class="i">{html.escape(m.group(1))}</code>')
        return f"\x00{len(codes) - 1}\x00"

    s = html.escape(re.sub(r"`([^`]+)`", stash, text or ""))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


TOKEN = re.compile(r'(?P<cm>#[^\n]*)|(?P<st>[rbfu]{0,2}("""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"[^"\n]*"|\'[^\'\n]*\'))'
                   r'|(?P<dec>@[\w.]+)|(?P<word>[A-Za-z_]\w*)')
TYPES = {"str", "int", "float", "bool", "list", "dict", "None", "Literal", "Annotated", "TypedDict"}


def highlight(code: str) -> str:
    out, pos = [], 0
    for m in TOKEN.finditer(code):
        out.append(html.escape(code[pos:m.start()]))
        tok = html.escape(m.group())
        if m.group("cm"):
            out.append(f'<span class="cm">{tok}</span>')
        elif m.group("st"):
            out.append(f'<span class="st">{tok}</span>')
        elif m.group("dec"):
            out.append(f'<span class="fn">{tok}</span>')
        elif m.group() in ("True", "False", "None") or keyword.iskeyword(m.group()):
            out.append(f'<span class="kw">{tok}</span>')
        elif m.group() in TYPES or (m.group()[0].isupper() and not m.group().isupper()):
            out.append(f'<span class="ty">{tok}</span>')
        else:
            out.append(tok)
        pos = m.end()
    out.append(html.escape(code[pos:]))
    return "".join(out)


def console(text: str) -> str:
    lines = ['<span class="p">&gt;</span> output']
    for line in text.strip("\n").split("\n"):
        if line.startswith("+"):
            lines.append(f'<span class="ok">{html.escape(line[1:])}</span>')
        elif line.startswith("!"):
            lines.append(f'<span class="err">{html.escape(line[1:])}</span>')
        else:
            lines.append(html.escape(line))
    return "\n".join(lines)


def pane(p: dict) -> str:
    if "out" in p:
        return f'<pre class="out">{console(p["out"])}</pre>'
    label = f'<div class="filelabel">{html.escape(p["label"])}</div>' if p.get("label") else ""
    return f'<div>{label}<pre class="code">{highlight(p["code"].strip(chr(10)))}</pre></div>'


def visual(v: dict) -> str:
    t = v["type"]
    if t == "flow":
        sep = f'<div class="sep">{html.escape(v.get("sep", "→"))}</div>'
        boxes = [f'<div class="fbox {s.get("color") or COLORS[i % 5]}"><div class="k">{inline(s.get("k", ""))}</div>'
                 f'<div class="v">{html.escape(s.get("v", ""))}</div><p>{inline(s.get("p", ""))}</p></div>'
                 for i, s in enumerate(v["steps"])]
        return f'<div class="flow mt">{sep.join(boxes)}</div>'
    if t == "cards":
        cards = []
        for c in v["items"]:
            parts = [f'<div class="sn">{c["sn"]}</div>' if c.get("sn") else "",
                     f'<div class="icon">{c["icon"]}</div>' if c.get("icon") else "",
                     f'<div class="tag">{inline(c["tag"])}</div>' if c.get("tag") else "",
                     f'<h3>{inline(c["h"])}</h3>' if c.get("h") else "",
                     f'<p>{inline(c.get("p", ""))}</p>' if c.get("p") else ""]
            cls = "card" + (" " + c["cls"] if c.get("cls") else "")
            cards.append(f'<div class="{cls}">{"".join(parts)}</div>')
        cols = v.get("cols", len(cards))
        grid = "steps5" if cols == 5 else f"grid{cols}"
        return f'<div class="{grid} mt">{"".join(cards)}</div>'
    if t == "table":
        head = "".join(f"<th>{inline(h)}</th>" for h in v["head"])
        rows = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in v["rows"])
        return f'<table class="t mt"><tr>{head}</tr>{rows}</table>'
    if t == "compare":
        cols = []
        for side in ("left", "right"):
            c = v[side]
            items = "".join(f"<li>{inline(x)}</li>" for x in c["items"])
            cols.append(f'<div class="col {side}"><h3>{inline(c["h"])}</h3><ul>{items}</ul></div>')
        neutral = " neutral" if v.get("mode") == "neutral" else ""
        return f'<div class="compare mt{neutral}">{"".join(cols)}</div>'
    if t == "method":
        cards = [("m1", "Step 1", "Learn prompt", "Ask your AI assistant the question in the purple box. Read the answer."),
                 ("m2", "Step 2", "Code snippet", "Type the smallest working code yourself, and run it."),
                 ("m3", "Step 3", "Run prompt", "Change what the model receives and watch the output change.")]
        strip = "".join(f'<div class="mcard {c}"><div class="big">{b}</div><h3>{h}</h3><p>{p}</p></div>' for c, b, h, p in cards)
        return f'<div class="method">{strip}</div><div class="stats">{inline(v["stats"])}</div>'
    if t == "road":
        stops = []
        for i, s in enumerate(v["stops"]):
            final = " final" if i == len(v["stops"]) - 1 else ""
            stops.append(f'<div class="stop{final}"><div class="dot">{html.escape(s["dot"])}</div>'
                         f'<div class="ico">{s["ico"]}</div><p>{inline(s["p"])}</p></div>')
        return f'<div class="road n{len(stops)}">{"".join(stops)}</div>'
    raise ValueError(f"unknown visual type {t!r}")


def block(i: int, b: dict) -> str:
    tag = f'<span class="ptag">PROMPT #{b["prompt"]}</span>' if b.get("prompt") else ""
    parts = [f'<div class="label"><div class="num">{i}</div><h2>{inline(b["title"])}</h2>{tag}</div>']
    if b.get("lead"):
        parts.append(f'<p class="lead">{inline(b["lead"])}</p>')
    if b.get("panes"):
        panes = "".join(pane(p) for p in b["panes"])
        if len(b["panes"]) == 1:
            parts.append(panes)
        else:
            ratio = b.get("ratio", "1.15fr 1fr")
            parts.append(f'<div class="grid2" style="grid-template-columns: {ratio};">{panes}</div>')
    if b.get("visual"):
        parts.append(visual(b["visual"]))
    if b.get("callout"):
        c = b["callout"]
        parts.append(f'<div class="callout {c["type"]}"><div class="ct">{inline(c["title"])}</div>{inline(c["text"])}</div>')
    return "<section>" + "".join(parts) + "</section>"


def page(lec: dict) -> str:
    badges = "".join(f'<span class="badge">{inline(b)}</span>' for b in lec["badges"])
    blocks = "\n".join(block(i + 1, b) for i, b in enumerate(lec["blocks"]))
    tks = "".join(f'<div class="tk">{inline(t)}</div>' for t in lec["takeaways"])
    run = lec["run"]
    items = "".join(f'<li><b>{html.escape(label)}</b><code>{html.escape(cmd).replace(chr(10), "<br>")}</code></li>'
                    for label, cmd in run["items"])
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Lecture {lec["n"]} Infographic</title>
<link rel="stylesheet" href="infographic.css">
<script>addEventListener('load',()=>{{document.body.dataset.h=Math.ceil(document.querySelector('.page').getBoundingClientRect().height)}})</script>
</head><body><div class="page">
<header class="hero">
  <img class="logo" src="brand/logo-dark.svg" alt="LangChain">
  <div class="kicker">{BRAND} · Section {lec["section"]} · Lecture {lec["n"]}</div>
  <h1>{inline(lec["title"])}</h1>
  <div class="hook">{inline(lec["hook"])}</div>
  <div class="badges">{badges}</div>
</header>
{blocks}
<section><div class="takeaways"><h3>Key takeaways</h3>{tks}</div></section>
<div class="run"><h3>Run it<small>{inline(run["note"])}</small></h3><ol>{items}</ol></div>
<div class="foot"><span>Try it: {inline(lec["tryit"])}</span><span>{BRAND} · The 250-Prompt Method</span></div>
<div class="legal">{LEGAL}</div>
</div></body></html>
'''


def main():
    first = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    last = int(sys.argv[2]) if len(sys.argv) > 2 else (first if len(sys.argv) > 1 else 999)
    built = 0
    for lec in LECTURES:
        if first <= lec["n"] <= last:
            (HERE / f'lecture{lec["n"]:02d}_infographic.html').write_text(page(lec), encoding="utf-8")
            built += 1
    print(f"built {built} lecture pages")


if __name__ == "__main__":
    main()
