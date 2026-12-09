# Prompt #201 - LangGraph Studio with langgraph dev
# langgraph.json (in this folder) tells the dev server where the graph is.
#   pip install -U "langgraph-cli[inmem]"
#   cd course_code\s12_langgraph
#   langgraph dev

from p188_agent_from_scratch import builder

graph = builder.compile()  # no checkpointer: the server adds its own

if __name__ == "__main__":
    graph.get_graph().print_ascii()  # the same graph Studio will draw
