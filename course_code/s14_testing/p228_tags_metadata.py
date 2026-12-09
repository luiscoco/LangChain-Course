# Prompt #228 - Tags and metadata on runs
# Label every run so you can filter, group and compare them in LangSmith.

from p226_read_trace import TraceTree
from lumen_app import build_agent

agent = build_agent("anthropic:claude-haiku-5-5")

for user, question in [("ana", "Do you have Emma?"),
                       ("leo", "Where is order 1043?")]:
    tree = TraceTree()
    agent.invoke(
        {"messages": [("user", question)]},
        config={"run_name": "shop-chat",
                "tags": ["web-chat", "prompt-v2"],
                "metadata": {"user_id": user, "shop": "madrid"},
                "callbacks": [tree]})
    root = tree.root
    model_run = root.child_runs[0].child_runs[0]  # tags reach every child run
    print(f"{root.name} | tags {root.tags} | user {root.metadata['user_id']}")
    print(f"  {model_run.name} also has 'prompt-v2':",
          "prompt-v2" in model_run.tags)
