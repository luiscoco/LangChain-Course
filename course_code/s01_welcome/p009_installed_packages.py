# Prompt #9 - Installing langchain and a provider package
# No API key needed. Install first with:  pip install langchain langchain-anthropic

from importlib.metadata import PackageNotFoundError, version

# langchain brings langchain-core and langgraph;
# langchain-anthropic brings the "anthropic" SDK.
packages = ["langchain", "langchain-anthropic", "langchain-core",
            "langgraph", "anthropic"]

for name in packages:
    try:
        print(f"{name:<20} {version(name)}")
    except PackageNotFoundError:
        print(f"{name:<20} not installed")
