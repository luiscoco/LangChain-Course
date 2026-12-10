"""Applies live outputs to every lesson whose output differs, except the files listed in KEEP and HOLD.

Usage: .venv\\Scripts\\python.exe _course_doc\\apply_live_selected.py [--dry] [--only REGEX]
--only: apply just the lessons whose file name matches REGEX (e.g. "p044_|p149_").
Outputs longer than MAX_LINES are cut, with a visible "... (N more lines)" line, so lessons stay readable.
"""
import re
import sys

import apply_live as A

MAX_LINES = 20

# The live harness sees something other than what a student sees: keep the lesson's output.
KEEP = {
    "p008_venv_check.py",        # would print this machine's private folder path
    "p201_studio.py",            # harness prints the graph; students see the `langgraph dev` banner
    "p211_lumen_server.py",      # a stdio server prints nothing
    "p218_fake_model_test.py", "p219_tool_calls_test.py", "p220_tools_test.py",
    "p221_agent_messages_test.py", "p222_graph_node_test.py", "p223_guard_test.py",  # pytest -v view
    "p123_count_tool_calls.py",  # its INFO log lines go to stderr, which the harness does not capture
    "p225_turn_on_tracing.py",   # no LangSmith key here: tracing shows as off
    "p227_traceable.py",         # the local trace tree is not printed without LangSmith
    "p234_fastapi_agent.py", "p235_threads.py", "p236_streaming.py", "p237_sse.py",  # client view
    "p244_requirements.py",      # prints this machine's folder path
    # Hand-merged from the 2026-12-10 Ollama live run: the lesson shows more than one run gives.
    "p160_chroma.py", "p178_index_folder.py",  # first run + second run (+ edit) in one block
    "p169_two_step_vs_agentic.py",  # two-step greeting answer trimmed, all four cases kept
    "p179_chat_citations.py",    # live stdin is not echoed: typed lines added back
    "p246_helpdesk_agent.py", "p247_capstone_api.py",  # long answers trimmed with "..."
}

# The real model no longer shows what the lesson teaches: the lesson needs a decision first.
# The 7 former HOLD lessons were resolved on 2026-12-10, and so were the 6 found by the first
# live run with real Ollama embeddings (p171 p173 p176 p180 p246 p247: code or question changed).
HOLD = set()


# Structured output (an ASCII graph, a JSON object) is never cut: half a diagram is useless.
NOCUT = {"p062_get_graph.py", "p116_trip_plan.py"}


def cut(text: str, name: str = "") -> str:
    lines = text.split("\n")
    if len(lines) <= MAX_LINES or name in NOCUT:
        return text
    return "\n".join(lines[:MAX_LINES - 1] + [f"... ({len(lines) - MAX_LINES + 1} more lines)"])


def main():
    dry = "--dry" in sys.argv
    only = re.compile(sys.argv[sys.argv.index("--only") + 1]) if "--only" in sys.argv else None
    content = A.CONTENT.read_text(encoding="utf-8-sig")
    pattern = re.compile(r"(label = 'course_code/[^']*/(p\d{3}[^']*\.py)'.*?output = @'\r?\n)(.*?)(\r?\n'@)", re.S)
    changed, kept, held, cuts = [], [], [], []
    pieces, pos = [], 0
    for m in pattern.finditer(content):
        name, old = m.group(2), m.group(3)
        if only and not only.search(name):
            continue
        new = A.live_output(name)
        if new is None or new.strip() == old.replace("\r", "").strip():
            continue
        if name in KEEP:
            kept.append(name)
            continue
        if name in HOLD:
            held.append(name)
            continue
        short = cut(new, name)
        if short != new:
            cuts.append(name)
        pieces += [content[pos:m.start(3)], short]
        pos = m.end(3)
        changed.append(name)
    pieces.append(content[pos:])
    print(f"applied {len(changed)}, kept {len(kept)}, held {len(held)}, cut to {MAX_LINES} lines: {cuts}")
    if not dry:
        A.CONTENT.write_text("".join(pieces), encoding="utf-8-sig")


if __name__ == "__main__":
    main()
