"""Builds one 16:9 infographic HTML page per prompt from prompts.json + content/sNN.json.

Run:  pwsh -File infographics\\prompts\\export_prompts.ps1      (prompts.json from the course document)
      .venv\\Scripts\\python.exe infographics\\prompts\\build_pages.py [first [last]]
Pages go to infographics/prompts/html/promptNNN.html; render them with render_prompts.ps1 (PNG in prompts/png).

Content schema (one object per prompt, in content/sNN.json as a JSON list; NN = section):
  n          prompt number (the course's prompt unit number, as in course_code/pNNN_*.py)
  title      short title (<= 48 chars); defaults to the concept title in prompts.json
  hook       1-2 sentences; **bold** and `code` allowed
  kind       concept | project
  nokey      true when the code runs without an API key
  visual     {title, type, ...}   type = flow | compare | cards | table | steps
             flow:    steps: [{k, v, p}]            3-5 boxes, left to right
             compare: left/right: {h, items: []}, mode: good-bad | neutral
             cards:   items: [{icon?, tag?, h?, p}] 2-4 cards
             table:   head: [..], rows: [[..]]       <= 6 rows, <= 4 columns
             steps:   items: [{h, p}]                3-5 numbered steps
  code       optional Python (<= 16 lines; <= 62 chars wide when output is given)
  codeLabel  optional caption above the code
  output     optional console output (<= 9 lines, <= 46 chars wide)
  callout    optional {type: tip | warn | idea, title, text}
  takeaways  3-4 short strings
  tryit      one line
"""
import html
import json
import keyword
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "html"
KIND = {"concept": "Concept", "project": "Project", "exercise": "Exercise", "review": "Review"}
LEGAL = ("LangChain and the LangChain logo are trademarks of LangChain, Inc. "
         "This course is independent and not endorsed by LangChain, Inc.")
LIMITS = {"code": (16, 62), "output": (9, 46)}
FLOW_COLORS = ["c-slate", "c-blue", "c-purple", "c-teal", "c-green"]
TYPES = {"str", "int", "float", "bool", "list", "dict", "tuple", "set", "None", "Any", "Optional", "Literal",
         "Union", "Annotated", "TypedDict"}


def inline(text: str) -> str:
    """Escape text, then allow `code` and **bold**."""
    codes = []

    def stash(m):
        codes.append(f'<code class="i">{html.escape(m.group(1))}</code>')
        return f"\x00{len(codes) - 1}\x00"

    s = html.escape(re.sub(r"`([^`]+)`", stash, text or ""))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


TOKEN = re.compile(r'(?P<cm>#[^\n]*)|(?P<st>[rbfu]{0,2}("""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"[^"\n]*"|\'[^\'\n]*\'))'
                   r'|(?P<dec>@[\w.]+)|(?P<word>[A-Za-z_]\w*)')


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
    lines = []
    for line in text.rstrip("\n").split("\n"):
        esc = html.escape(line)
        if line.startswith(">"):
            esc = f'<span class="p">&gt;</span>{esc[4:]}'
        elif re.search(r"Error|Exception|Traceback|failed|✗", line):
            esc = f'<span class="err">{esc}</span>'
        elif line.startswith("#"):
            esc = f'<span class="dim">{esc}</span>'
        lines.append(esc)
    return "\n".join(lines)


def visual(v: dict) -> str:
    t = v["type"]
    if t == "flow":
        boxes = [f'<div class="fbox {FLOW_COLORS[i % 5] if len(v["steps"]) > 1 else "c-blue"}">'
                 f'<div class="k">{inline(s.get("k", ""))}</div><div class="v">{html.escape(s.get("v", ""))}</div>'
                 f'<p>{inline(s.get("p", ""))}</p></div>' for i, s in enumerate(v["steps"])]
        return '<div class="flow">' + '<div class="sep">→</div>'.join(boxes) + "</div>"
    if t == "compare":
        neutral = v.get("mode") == "neutral"
        cols = []
        for side in ("left", "right"):
            c = v[side]
            items = "".join(f"<li>{inline(x)}</li>" for x in c["items"])
            cols.append(f'<div class="col {side}"><h3>{inline(c["h"])}</h3><ul>{items}</ul></div>')
        return f'<div class="compare{" neutral" if neutral else ""}">{"".join(cols)}</div>'
    if t == "cards":
        n = len(v["items"])
        cards = []
        for i, c in enumerate(v["items"]):
            cls = "card" + (" tint" if c.get("highlight") else "")
            parts = [f'<div class="icon">{c["icon"]}</div>' if c.get("icon") else "",
                     f'<div class="tag">{inline(c["tag"])}</div>' if c.get("tag") else "",
                     f'<h3>{inline(c["h"])}</h3>' if c.get("h") else "",
                     f'<p>{inline(c.get("p", ""))}</p>']
            cards.append(f'<div class="{cls}">{"".join(parts)}</div>')
        return f'<div class="grid{min(max(n, 2), 4)}">{"".join(cards)}</div>'
    if t == "table":
        head = "".join(f"<th>{inline(h)}</th>" for h in v["head"])
        rows = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in v["rows"])
        return f'<table class="t"><tr>{head}</tr>{rows}</table>'
    if t == "steps":
        n = len(v["items"])
        items = "".join(f'<div class="step"><div class="sn">{i + 1}</div><h3>{inline(s["h"])}</h3>'
                        f'<p>{inline(s.get("p", ""))}</p></div>' for i, s in enumerate(v["items"]))
        return f'<div class="steps n{min(max(n, 3), 5)}">{items}</div>'
    raise ValueError(f"unknown visual type {t!r}")


def page(p: dict, section: dict, c: dict) -> str:
    n = p["n"]
    badges = [f'<span class="badge kind">{KIND.get(c.get("kind"), "Concept")}</span>',
              f'<span class="badge">Section {section["n"]} · {html.escape(section["name"])}</span>',
              f'<span class="badge">Lecture {p["lecture"]}</span>']
    if c.get("nokey"):
        badges.append('<span class="badge free">No API key needed</span>')
    prompt_text = p["learn"]

    def block(num: int, title: str, inner: str) -> str:
        return f'<div class="blk"><div class="label"><div class="num">{num}</div><h2>{inline(title)}</h2></div>{inner}</div>'

    v = c["visual"]
    left = [block(1, v["title"], visual(v))]
    right = []
    tks = "".join(f'<div class="tk">{inline(t)}</div>' for t in c["takeaways"])
    takeaways = f'<div class="takeaways"><h3>Key takeaways</h3>{tks}</div>'
    callout = ""
    if c.get("callout"):
        co = c["callout"]
        callout = (f'<div class="callout {co.get("type", "tip")}"><div class="ct">{inline(co.get("title", ""))}</div>'
                   f'{inline(co.get("text", ""))}</div>')
    for key, (rows, width) in LIMITS.items():
        if key not in c and p.get(key):  # use the lesson's own code / output when it fits
            text = p[key].rstrip()
            if len(text.split("\n")) <= rows and max(map(len, text.split("\n"))) <= width:
                c = {**c, key: text}
        if c.get(key):
            lines = c[key].rstrip().split("\n")
            if len(lines) > rows or max(map(len, lines)) > width + 4:
                WARN.append(f"#{n} {key}: {len(lines)} lines, {max(map(len, lines))} wide")
    if c.get("code") or c.get("output"):
        label = c.get("codeLabel") or (p["file"].rsplit("/", 1)[-1] if c.get("code") else "What you see")
        parts = []
        if c.get("code"):
            parts.append(f'<pre class="code">{highlight(c["code"].rstrip())}</pre>')
        if c.get("output"):
            parts.append(f'<pre class="out">{console(c["output"])}</pre>')
        right.append(block(2, label, '<div class="col" style="gap:12px">' + "".join(parts) + "</div>"))
        if callout:
            right.append(callout)
        left.append(takeaways)
        cols = f'<div class="cols two"><div class="col">{"".join(left)}</div><div class="col">{"".join(right)}</div></div>'
    else:
        left += [callout, takeaways] if callout else [takeaways]
        cols = f'<div class="cols one"><div class="col">{"".join(left)}</div></div>'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Prompt {n} Infographic</title>
<link rel="stylesheet" href="../prompt.css">
<script>
// Scale the body so it fills the 16:9 canvas without overflowing (widening it as it shrinks).
addEventListener('load', () => {{
  const main = document.querySelector('.main'), fit = document.querySelector('.fit');
  const W = 1488, avail = main.clientHeight - 24;
  let s = 1;
  for (let i = 0; i < 8; i++) {{
    fit.style.width = (W / s) + 'px';
    const next = Math.max(0.55, Math.min(1.18, avail / fit.offsetHeight));
    if (Math.abs(next - s) < 0.003) break;
    s = next;
  }}
  fit.style.width = (W / s) + 'px';
  while (fit.offsetHeight * s > avail && s > 0.55) {{ s -= 0.01; fit.style.width = (W / s) + 'px'; }}
  fit.style.transform = `scale(${{s}})`;
  document.body.dataset.s = s.toFixed(3);
  document.body.dataset.over = fit.offsetHeight * s > avail + 2 ? '1' : '0';
}});
</script>
</head><body><div class="page">
<header class="hero">
  <div>
    <div class="kicker">LangChain Masterclass · Section {section["n"]} · <b>Prompt {n}</b></div>
    <h1>{inline(c.get("title") or p["title"])}</h1>
    <div class="hook">{inline(c["hook"])}</div>
    <div class="badges">{"".join(badges)}</div>
  </div>
  <div class="ask"><div class="k"><span class="who">💬</span>Prompt #{n} · send this to Claude</div>
    <p>{html.escape(prompt_text)}</p></div>
</header>
<div class="main"><div class="fit">{cols}</div></div>
<div class="foot"><span class="try"><b>Try it:</b> {inline(c["tryit"])}</span>
  <span class="brand"><img class="flogo" src="../../brand/logo-light.svg" alt="LangChain">The 250-Prompt Method</span></div>
<div class="legal">{LEGAL}</div>
</div></body></html>
'''


WARN: list[str] = []


def main():
    first = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    last = int(sys.argv[2]) if len(sys.argv) > 2 else first if len(sys.argv) > 1 else 250
    data = json.loads((HERE / "prompts.json").read_text(encoding="utf-8-sig"))
    sections = {sec["n"]: sec for sec in data["sections"]}
    content = {}
    for f in sorted((HERE / "content").glob("s*.json")):
        for c in json.loads(f.read_text(encoding="utf-8")):
            content[c["n"]] = c
    OUT.mkdir(exist_ok=True)
    built, missing = 0, []
    for p in data["prompts"]:
        if not first <= p["n"] <= last:
            continue
        if p["n"] not in content:
            missing.append(p["n"])
            continue
        (OUT / f'prompt{p["n"]:03d}.html').write_text(page(p, sections[p["section"]], content[p["n"]]),
                                                      encoding="utf-8")
        built += 1
    print(f"built {built} pages" + (f"; no content yet for {len(missing)}: {missing[:10]}..." if missing else ""))
    for w in WARN:
        print("  too big:", w)


if __name__ == "__main__":
    main()
