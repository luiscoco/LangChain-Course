# Prompt #225 - Turning on tracing
# Set LANGSMITH_TRACING, LANGSMITH_API_KEY and LANGSMITH_PROJECT first.
# Run prompt: "Do you have Dune? And where is order 1042?"

import os

from langchain_core.tracers.langchain import wait_for_all_tracers

from lumen_app import build_agent

print("tracing:", os.getenv("LANGSMITH_TRACING", "off"),
      "| project:", os.getenv("LANGSMITH_PROJECT", "default"))

agent = build_agent("anthropic:claude-haiku-5-5")  # no tracing code at all
question = "Do you have Dune? And where is order 1042?"
result = agent.invoke({"messages": [("user", question)]})
print(result["messages"][-1].text)

wait_for_all_tracers()  # send the last traces before the script ends
