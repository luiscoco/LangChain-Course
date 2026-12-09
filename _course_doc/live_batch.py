"""Runs many course files for real in ONE Python process: LangChain is imported once, so it is much faster
than live_run.py (one process per file) on a slow machine. Nothing is faked. Outputs go to live_outputs/.

Usage: .venv\\Scripts\\python.exe _course_doc\\live_batch.py p013_type_hints.py p086_tool_decorator.py ...
"""
import asyncio
import builtins
import contextlib
import io
import json
import re
import os
import runpy
import sys
import time
import traceback
from pathlib import Path

from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = ROOT / "course_code"
OUT = HERE / "live_outputs"

sys.path.insert(0, str(HERE))
import langsmith.run_trees  # noqa: E402
import test_snippets  # noqa: E402  (for INPUTS, ARGS, CLEAN, API_CALLS, IMPORT_ONLY, call_api)
from live_run import dollars, ollama_running, select, skip_reason  # noqa: E402
from langchain_core.globals import set_llm_cache  # noqa: E402
from langchain_core.callbacks import get_usage_metadata_callback  # noqa: E402

load_dotenv(ROOT / ".env", override=True)  # the harness set a fake key on import
langsmith.run_trees._CLIENT = None  # and an offline LangSmith client


def run(path: Path) -> tuple[bool, str, dict]:
    for name in test_snippets.CLEAN.get(path.name, []):
        target = path.parent / name
        if target.is_dir():
            import shutil
            shutil.rmtree(target, ignore_errors=True)
        else:
            target.unlink(missing_ok=True)
    for name, module in list(sys.modules.items()):  # sibling files: import them fresh
        if str(getattr(module, "__file__", "") or "").startswith(str(CODE)):
            del sys.modules[name]
    if str(path.parent) not in sys.path:
        sys.path.insert(0, str(path.parent))
    typed = iter(test_snippets.INPUTS.get(path.name, []))
    builtins.input = lambda prompt="": (print(prompt, end=""), print(answer := next(typed)), answer)[2]
    sys.argv = [str(path)] + test_snippets.ARGS.get(path.name, [])
    set_llm_cache(None)  # a cache set by an earlier file must not answer for this one
    out = io.StringIO()
    usage = {}
    ok = True
    with get_usage_metadata_callback() as callback:
        try:
            with contextlib.redirect_stdout(out):
                if path.name in test_snippets.API_CALLS:
                    namespace = runpy.run_path(str(path), run_name="imported")
                    test_snippets.call_api(namespace, test_snippets.API_CALLS[path.name])
                else:
                    mode = "imported" if path.name in test_snippets.IMPORT_ONLY else "__main__"
                    runpy.run_path(str(path), run_name=mode)
        except (Exception, SystemExit):
            ok = False
            out.write("\n--- stderr ---\n" + traceback.format_exc())
        usage = callback.usage_metadata
    asyncio.set_event_loop(asyncio.new_event_loop())  # a fresh loop for the next file
    return ok, out.getvalue(), usage


def main():
    args = sys.argv[1:]
    budget = float(args[args.index("--budget") + 1]) if "--budget" in args else 1.00
    names = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--budget")]
    have_ollama = ollama_running()
    rows, total = [], 0.0
    for path in select(names):
        folder = path.parent.name if path.parent != ROOT else "root"
        reason = skip_reason(path, have_ollama) or (f"budget of ${budget:.2f} reached" if total >= budget else None)
        if path.name.endswith("_test.py") and not reason:
            reason = "pytest file: offline by design (run it with pytest)"
        if reason:
            print(f"SKIP  {folder}/{path.name}  ({reason})", flush=True)
            rows.append((folder, path.name, "SKIP", 0, 0, 0.0, reason))
            continue
        start = time.perf_counter()
        ok, text, usage = run(path)
        seconds = time.perf_counter() - start
        cost = dollars(usage)
        total += cost
        text = re.sub(r"sk-ant-[\w-]*\.\.\.[\w-]{4}", "sk-ant-...WXYZ", text)  # never save a key fragment
        target = OUT / folder / (path.stem + ".txt")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        tokens = sum(u.get("total_tokens", 0) for u in usage.values())
        status = "PASS" if ok else "FAIL"
        print(f"{status}  {folder}/{path.name}  {seconds:.1f} s  {tokens} tokens  ${cost:.4f}", flush=True)
        if not ok:
            print("      " + text.strip().splitlines()[-1], flush=True)
        first = next((line for line in text.splitlines() if line.strip()), "")
        rows.append((folder, path.name, status, round(seconds, 1), tokens, cost, first[:80]))
    lines = ["| File | Result | Seconds | Tokens | Cost | First line / reason |", "|---|---|---|---|---|---|"]
    lines += [f"| {f}/{n} | {st} | {sec} | {tok} | ${c:.4f} | {note.replace('|', '/')} |"
              for f, n, st, sec, tok, c, note in rows]
    counts = {st: sum(1 for r in rows if r[2] == st) for st in ("PASS", "FAIL", "SKIP")}
    summary = (f"{counts['PASS']} passed, {counts['FAIL']} failed, {counts['SKIP']} skipped. "
               f"Spend: ${total:.4f}")
    lines.append(f"\n**{summary}**")
    if names in ([], ["all"]):
        (OUT / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
