"""Writes 'Learn LangChain in 250 Prompts - Illustrated.docx': a copy of the prompts document with each
prompt's infographic placed right under it. The original document is not changed.

Run through build_illustrated_doc.ps1 (it first makes the smaller JPEG copies in docx_img/).

Options: --first N --last M keep only the sections inside prompts N..M (the title and intro stay), and
--out NAME writes to ROOT/NAME. Used to make files small enough for GitHub (under 50 MB), e.g.
  --first 1 --last 117 --out "Learn LangChain in 250 Prompts - Illustrated (Part 1).docx"
(117/118 is the section boundary nearest the middle: Section 7 ends at 117.)
"""
import argparse
import re
import struct
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
SRC = ROOT / "Learn LangChain in 250 Prompts.docx"  # made by build_prompts_doc.py
DST = ROOT / "Learn LangChain in 250 Prompts - Illustrated.docx"
PNG_DIR = HERE / "png"
JPG_DIR = HERE / "docx_img"
EMU_PER_TWIP = 635

PARA = re.compile(r"<w:p[ >].*?</w:p>", re.S)
TEXT = re.compile(r"<w:t(?: [^>]*)?>([^<]*)</w:t>")


def png_size(path: Path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def drawing(n: int, rid: str, cx: int, cy: int) -> str:
    a = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
    pic = 'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"'
    return (
        '<w:p><w:pPr><w:spacing w:before="60" w:after="360"/><w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
        '<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{5000 + n}" name="Prompt {n} infographic" descr="Infographic for prompt {n}"/>'
        f'<wp:cNvGraphicFramePr><a:graphicFrameLocks {a} noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        f'<a:graphic {a}><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic {pic}><pic:nvPicPr><pic:cNvPr id="{5000 + n}" name="prompt{n:03d}.jpg"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
        '</wp:inline></w:drawing></w:r></w:p>'
    )


def keep_with_next(p: str) -> str:
    """Keeps the prompt paragraph on the same page as its picture."""
    if "<w:keepNext/>" in p or "<w:pPr>" not in p:
        return p
    m = re.search(r"<w:pStyle [^>]*/>", p)
    if m:
        return p[:m.end()] + "<w:keepNext/>" + p[m.end():]
    return p.replace("<w:pPr>", "<w:pPr><w:keepNext/>", 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", type=int, default=1)
    ap.add_argument("--last", type=int, default=250)
    ap.add_argument("--out", help="output file name in the project root")
    args = ap.parse_args()
    dst = ROOT / args.out if args.out else DST
    partial = (args.first, args.last) != (1, 250)

    with zipfile.ZipFile(SRC) as z:
        parts = {name: z.read(name) for name in z.namelist()}
    doc = parts["word/document.xml"].decode("utf-8")

    # The infographics are 16:9, so this copy uses landscape pages with 1.5 cm margins to show them large.
    sect = re.search(r'<w:pgSz w:w="(\d+)" w:h="(\d+)"/><w:pgMar w:top="(\d+)" w:right="(\d+)" w:bottom="(\d+)" w:left="(\d+)"', doc)
    pw, ph = sorted(map(int, sect.groups()[:2]), reverse=True)
    top = right = bottom = left = 850
    doc = (doc[:sect.start()] + f'<w:pgSz w:w="{pw}" w:h="{ph}" w:orient="landscape"/><w:pgMar w:top="{top}" '
           f'w:right="{right}" w:bottom="{bottom}" w:left="{left}"' + doc[sect.end():])
    max_w = (pw - left - right) * EMU_PER_TWIP
    max_h = (ph - top - bottom - 900) * EMU_PER_TWIP  # room for the prompt line above the picture

    rels = parts["word/_rels/document.xml.rels"].decode("utf-8")
    module_range, out, pos, added, missing = None, [], 0, 0, []
    title_done = False
    for m in PARA.finditer(doc):
        p = m.group()
        text = "".join(TEXT.findall(p)).strip()
        out.append(doc[pos:m.start()])
        pos = m.end()
        mod = re.match(r"Section \d+: .+ \((\d+)–(\d+)\)$", text)
        if mod:
            module_range = (int(mod[1]), int(mod[2]))
        in_part = module_range is None or (args.first <= module_range[0] and module_range[1] <= args.last)
        if partial and not in_part and text:
            continue  # a section outside this part: drop its heading, intro and prompts
        if partial and not title_done and text:
            title_done = True  # the first paragraph is the title: say which part this is
            head, tag, tail = p.rpartition("</w:t>")
            p = f"{head} — Prompts {args.first}–{args.last}{tag}{tail}"
        num = re.match(r"(\d{1,3})\.\s*\S", text)
        if not (num and module_range and module_range[0] <= int(num[1]) <= module_range[1]):
            out.append(p)
            continue
        n = int(num[1])
        jpg, png = JPG_DIR / f"prompt{n:03d}.jpg", PNG_DIR / f"prompt{n:03d}.png"
        if not (jpg.exists() and png.exists()):
            missing.append(n)
            out.append(p)
            continue
        w, h = png_size(png)
        cx = min(max_w, int(max_h * w / h))
        cy = int(cx * h / w)
        rid = f"rIdPrompt{n:03d}"
        parts[f"word/media/prompt{n:03d}.jpg"] = jpg.read_bytes()
        rels = rels.replace("</Relationships>",
                            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                            f'relationships/image" Target="media/prompt{n:03d}.jpg"/></Relationships>')
        out.append(keep_with_next(p) + drawing(n, rid, cx, cy))
        added += 1
    out.append(doc[pos:])

    parts["word/document.xml"] = "".join(out).encode("utf-8")
    parts["word/_rels/document.xml.rels"] = rels.encode("utf-8")
    ct = parts["[Content_Types].xml"].decode("utf-8")
    if 'Extension="jpg"' not in ct:
        ct = ct.replace('<Default Extension="xml"', '<Default Extension="jpg" ContentType="image/jpeg"/><Default Extension="xml"')
    parts["[Content_Types].xml"] = ct.encode("utf-8")

    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data, compress_type=zipfile.ZIP_STORED if name.endswith(".jpg") else zipfile.ZIP_DEFLATED)
    print(f"{added} pictures added -> {dst.name} ({dst.stat().st_size / 1e6:.1f} MB)")
    if missing:
        print(f"no picture yet for {len(missing)} prompts: {missing[:15]}{'...' if len(missing) > 15 else ''}")
        sys.exit(1 if added == 0 else 0)


if __name__ == "__main__":
    main()
