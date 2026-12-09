# Prompt #226 - Reading a trace
# Prints the same run tree that LangSmith shows, with times and tokens.
# Run prompt: "Do you have Dune? And where is order 1042?"

from langchain_core.tracers.base import BaseTracer

from lumen_app import build_agent


class TraceTree(BaseTracer):
    """A tracer that keeps the finished run tree instead of sending it."""

    def __init__(self):
        super().__init__()
        self.root = None

    def _persist_run(self, run):
        self.root = run  # called once, for the top run, with all its children


def show(run, depth: int = 0):
    seconds = (run.end_time - run.start_time).total_seconds()
    line = f"{'  ' * depth}{run.name} [{run.run_type}] {seconds:.2f} s"
    if run.run_type == "llm":
        message = run.outputs["generations"][0][0]["message"]  # stored as JSON
        usage = message["kwargs"]["usage_metadata"]
        line += (f" | tokens {usage['input_tokens']} in,"
                 f" {usage['output_tokens']} out")
    if run.error:
        line += " | ERROR"
    print(line)
    for child in run.child_runs:
        show(child, depth + 1)


if __name__ == "__main__":
    agent = build_agent("anthropic:claude-haiku-5-5")
    tree = TraceTree()
    question = "Do you have Dune? And where is order 1042?"
    agent.invoke({"messages": [("user", question)]},
                 config={"callbacks": [tree], "run_name": "shop-chat"})
    show(tree.root)
