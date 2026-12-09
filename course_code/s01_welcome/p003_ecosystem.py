# Prompt #3 - The ecosystem: langchain, integrations, LangGraph and LangSmith
# No API key needed: this only checks which packages you have installed.

from importlib.metadata import PackageNotFoundError, version

packages = {
    "langchain-core": "the building blocks: messages, prompts, runnables",
    "langchain": "models, tools and agents (this course)",
    "langchain-anthropic": "the connection to Claude models",
    "langgraph": "the engine agents run on (Section 12)",
    "langsmith": "tracing and evals (Section 14)",
    "langchain-community": "hundreds of extra integrations (Section 10)",
}

for name, job in packages.items():
    try:
        installed = version(name)
    except PackageNotFoundError:
        installed = "-"
    print(f"{name:<20} {installed:<8} -> {job}")
