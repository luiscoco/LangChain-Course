# Prompt #238 - langgraph.json
# The graph that LangSmith Deployment (or "langgraph dev") serves.

import json
from pathlib import Path

from lumen_app import build_agent

# No checkpointer: the platform saves every thread for you.
graph = build_agent("anthropic:claude-haiku-5-5")

if __name__ == "__main__":
    config = json.loads((Path(__file__).parent / "langgraph.json").read_text())
    for name, target in config["graphs"].items():
        print(f"graph '{name}' -> {target}")
    print("dependencies:", config["dependencies"])
    print("nodes:", list(graph.get_graph().nodes))
