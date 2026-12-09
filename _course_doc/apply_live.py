"""Copies real outputs from live_outputs/ into the lessons' output blocks in course_content.ps1.

Usage: .venv\\Scripts\\python.exe _course_doc\\apply_live.py p013_type_hints.py p039_effort_max_tokens.py ...
Only the named files change. Lines longer than 82 characters are wrapped, a printed API key is masked,
and every change is listed so you can check the lesson text still matches the new output.
"""
import re
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTENT = HERE / "course_content.ps1"
LIVE = HERE / "live_outputs"
WIDTH = 82


def live_output(name: str) -> str | None:
    found = list(LIVE.glob(f"*/{Path(name).stem}.txt"))
    if not found:
        return None
    text = found[0].read_text(encoding="utf-8").replace("\r", "")  # print_ascii writes \r\n
    if "\n--- stderr ---" in text:
        if "Traceback" in text.split("\n--- stderr ---", 1)[1]:
            return None  # a failed run: keep the old output
        text = text.split("\n--- stderr ---", 1)[0]
    text = re.sub(r"sk-ant-[\w-]*\.\.\.[\w-]{4}", "sk-ant-...WXYZ", text)  # never show a real key
    lines = []
    for line in text.rstrip().splitlines():
        line = line.rstrip()
        lines += textwrap.wrap(line, WIDTH, subsequent_indent="  ", break_on_hyphens=False) or [""]
    return "\n".join(lines).replace("'@", "' @")  # a line starting with '@ would end the here-string


def main():
    content = CONTENT.read_text(encoding="utf-8-sig")
    for name in sys.argv[1:]:
        new = live_output(name)
        if new is None:
            print(f"SKIP {name}: no successful live output")
            continue
        pattern = re.compile(r"(label = 'course_code/[^']*/" + re.escape(name) + r"'.*?output = @'\r?\n)(.*?)(\r?\n'@)",
                             re.S)
        match = pattern.search(content)
        if not match:
            print(f"SKIP {name}: no lesson block with this label")
            continue
        if match.group(2).strip() == new.strip():
            print(f"SAME {name}")
            continue
        content = content[:match.start(2)] + new + content[match.end(2):]
        print(f"NEW  {name}\n  - " + match.group(2).replace("\n", "\n  - ") + "\n  + " + new.replace("\n", "\n  + "))
    CONTENT.write_text(content, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
