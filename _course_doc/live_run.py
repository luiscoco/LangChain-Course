"""Runs course_code files against the REAL model API, with nothing faked, and saves what they print.

Every file that calls a model costs real money. The key comes from the .env file in the course folder.
Run:  .venv\\Scripts\\python.exe _course_doc\\live_run.py s01_welcome s03_chat_models   (whole folders)
      .venv\\Scripts\\python.exe _course_doc\\live_run.py p101_first_agent.py            (one file)
      .venv\\Scripts\\python.exe _course_doc\\live_run.py all --budget 3                 (everything)
Options: --budget DOLLARS (default 1.00): stop starting new files once the estimated spend passes it.
         --dry: only list what would run or be skipped, and why.
Outputs: _course_doc/live_outputs/<folder>/<file>.txt and _course_doc/live_outputs/summary.md
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = ROOT / "course_code"
OUT = HERE / "live_outputs"
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"
load_dotenv(ROOT / ".env")

sys.path.insert(0, str(HERE))
from test_snippets import API_CALLS, ARGS, CLEAN, IMPORT_ONLY, INPUTS  # noqa: E402
load_dotenv(ROOT / ".env", override=True)  # the harness sets a fake key on import: use the real one

# US dollars per million tokens (input, output), checked December 2026. Prices change: check them.
PRICES = {"claude-haiku": (0.10, 0.50), "claude-sonnet": (2.00, 10.00), "claude-opus": (4.00, 20.00)}
NEEDS_OLLAMA = re.compile(r"init_embeddings|ChatOllama|from lumen import|from shop import|p245_rag_tools|"
                          r"p246_helpdesk|p247_capstone")
NEEDS_LANGSMITH = re.compile(r"from langsmith import .*(Client|evaluate)")
NEEDS_OTHER = {"p161_pgvector.py": "needs a PostgreSQL server with pgvector",
               "p180_page_numbers.py": "needs Ollama (it imports the RAG chain of p179)",
               "p250_smoke_check.py": "needs the capstone API running (and Ollama)"}


def ollama_running() -> bool:
    try:
        return httpx.Client(timeout=2).get("http://localhost:11434/api/tags").status_code == 200
    except Exception:
        return False


def skip_reason(path: Path, have_ollama: bool) -> str | None:
    source = path.read_text(encoding="utf-8")
    if path.name in NEEDS_OTHER:
        return NEEDS_OTHER[path.name]
    if NEEDS_OLLAMA.search(source) and not have_ollama:
        return "needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text'"
    if NEEDS_LANGSMITH.search(source) and not os.getenv("LANGSMITH_API_KEY"):
        return "needs LANGSMITH_API_KEY in .env"
    return None


def dollars(usage: dict) -> float:
    total = 0.0
    for name, u in usage.items():
        if u.get("total_cost") == 0:  # a cache hit
            continue
        price = next((p for prefix, p in PRICES.items() if name.startswith(prefix)), PRICES["claude-sonnet"])
        total += (u.get("input_tokens", 0) * price[0] + u.get("output_tokens", 0) * price[1]) / 1_000_000
    return total


def run_one(path: Path) -> dict:
    for name in CLEAN.get(path.name, []):
        target = path.parent / name
        shutil.rmtree(target, ignore_errors=True) if target.is_dir() else target.unlink(missing_ok=True)
    if path.name.endswith("_test.py"):  # pytest files: offline by design, no model calls
        command = [str(PYTHON), "-m", "pytest", str(path), "-q", "-p", "no:cacheprovider"]
    else:
        mode = "api" if path.name in API_CALLS else "import" if path.name in IMPORT_ONLY else "run"
        command = [str(PYTHON), str(HERE / "live_one.py"), str(path), mode] + ARGS.get(path.name, [])
    typed = "\n".join(INPUTS.get(path.name, [])) + "\n"
    start = time.perf_counter()
    try:
        done = subprocess.run(command, cwd=ROOT, input=typed, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=600,
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        stdout, stderr, code = done.stdout, done.stderr, done.returncode
    except subprocess.TimeoutExpired as e:
        stdout, stderr, code = e.stdout or "", "timed out after 600 s", 1
    seconds = time.perf_counter() - start
    usage = {}
    for line in stderr.splitlines():
        if line.startswith("@@USAGE@@"):
            usage = json.loads(line[len("@@USAGE@@"):])
    errors = "\n".join(line for line in stderr.splitlines() if not line.startswith("@@USAGE@@"))
    tokens = sum(u.get("total_tokens", 0) for u in usage.values())
    return {"ok": code == 0, "seconds": seconds, "usage": usage, "tokens": tokens, "cost": dollars(usage),
            "stdout": stdout, "stderr": errors}


def select(args: list[str]) -> list[Path]:
    if not args or args == ["all"]:
        return [ROOT / "hello_langchain.py"] + sorted(CODE.glob("s*/p*.py"))
    paths = []
    for arg in args:
        if (CODE / arg).is_dir():
            paths += sorted((CODE / arg).glob("p*.py"))
        else:
            paths += sorted(CODE.glob(f"s*/{arg}")) or ([ROOT / arg] if (ROOT / arg).exists() else [])
    return paths


def main():
    args = sys.argv[1:]
    budget = float(args[args.index("--budget") + 1]) if "--budget" in args else 1.00
    dry = "--dry" in args
    names = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--budget")]
    if not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("No ANTHROPIC_API_KEY: put it in the .env file in the course folder.")
    have_ollama = ollama_running()
    rows, spent = [], 0.0
    for path in select(names):
        folder = path.parent.name if path.parent != ROOT else "root"
        reason = skip_reason(path, have_ollama)
        if reason or dry or spent >= budget:
            why = reason or ("dry run" if dry else f"budget of ${budget:.2f} reached")
            print(f"SKIP  {folder}/{path.name}  ({why})")
            rows.append((folder, path.name, "SKIP", 0, 0, 0.0, why))
            continue
        result = run_one(path)
        spent += result["cost"]
        status = "PASS" if result["ok"] else "FAIL"
        target = OUT / folder / (path.stem + ".txt")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(result["stdout"] + ("\n--- stderr ---\n" + result["stderr"] if result["stderr"] else ""),
                          encoding="utf-8")
        first = next((line for line in result["stdout"].splitlines() if line.strip()), "")
        print(f"{status}  {folder}/{path.name}  {result['seconds']:.1f} s  {result['tokens']} tokens  "
              f"${result['cost']:.4f}  (total ${spent:.4f})")
        if not result["ok"]:
            print("      " + "\n      ".join(result["stderr"].strip().splitlines()[-4:]))
        rows.append((folder, path.name, status, round(result["seconds"], 1), result["tokens"], result["cost"],
                     first[:80]))
    OUT.mkdir(exist_ok=True)
    lines = ["| File | Result | Seconds | Tokens | Cost (est.) | First line / reason |", "|---|---|---|---|---|---|"]
    lines += [f"| {f}/{n} | {s} | {sec} | {tok} | ${c:.4f} | {note.replace('|', '/')} |"
              for f, n, s, sec, tok, c, note in rows]
    counts = {s: sum(1 for r in rows if r[2] == s) for s in ("PASS", "FAIL", "SKIP")}
    lines.append(f"\n**{counts['PASS']} passed, {counts['FAIL']} failed, {counts['SKIP']} skipped. "
                 f"Estimated spend: ${spent:.4f}** (prices used: {PRICES})")
    (OUT / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\n{counts['PASS']} passed, {counts['FAIL']} failed, {counts['SKIP']} skipped. Estimated spend ${spent:.4f}")
    print(f"Outputs: {OUT}")


if __name__ == "__main__":
    main()
