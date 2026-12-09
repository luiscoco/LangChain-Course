# Prompt #199 - @entrypoint and @task
# A workflow as plain Python functions: no nodes, no edges.

from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.func import entrypoint, task

model = init_chat_model("anthropic:claude-haiku-5-5")


@task
def outline(topic: str) -> list[str]:
    text = model.invoke(f"Give 3 short section titles for a blog post "
                        f"about {topic}. One per line, nothing else.").text
    return text.splitlines()


@task
def write_section(title: str) -> str:
    return model.invoke(f"Write one sentence for the section '{title}' "
                        "of a bookshop blog.").text


@entrypoint(checkpointer=InMemorySaver())  # saves each task's result
def blog_post(topic: str) -> str:
    titles = outline(topic).result()  # a task returns a future
    futures = [write_section(title) for title in titles]  # run in parallel
    return "\n".join(f"## {title}\n{future.result()}"
                     for title, future in zip(titles, futures))


config = {"configurable": {"thread_id": "post-1"}}
print(blog_post.invoke("reading in winter", config))
