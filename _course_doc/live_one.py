"""Runs ONE course file for real (no fakes) and reports its token usage. Used by live_run.py.

Usage: python _course_doc/live_one.py <file.py> [run|import|api]
Prints the file's own output, then one line '@@USAGE@@{json}' on stderr: tokens per model name.
"""
import json
import runpy
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

from langchain_core.callbacks import get_usage_metadata_callback  # noqa: E402

path = Path(sys.argv[1]).resolve()
mode = sys.argv[2] if len(sys.argv) > 2 else "run"
sys.path.insert(0, str(path.parent))  # like "python file.py": sibling files can be imported
sys.argv = [str(path)] + sys.argv[3:]

usage = {}
try:
    with get_usage_metadata_callback() as callback:
        if mode == "api":  # a FastAPI app: call its endpoints in-process, with the real model
            sys.path.insert(0, str(ROOT / "_course_doc"))
            import langsmith.run_trees
            import test_snippets  # for API_CALLS and call_api only
            langsmith.run_trees._CLIENT = None  # undo the harness's offline LangSmith client
            load_dotenv(ROOT / ".env", override=True)  # and its fake API key
            namespace = runpy.run_path(str(path), run_name="imported")
            test_snippets.call_api(namespace, test_snippets.API_CALLS[path.name])
        else:
            runpy.run_path(str(path), run_name="imported" if mode == "import" else "__main__")
        usage = callback.usage_metadata
finally:
    sys.stdout.flush()
    print("@@USAGE@@" + json.dumps(usage, default=str), file=sys.stderr)
