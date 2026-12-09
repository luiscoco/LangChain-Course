# Prompt #65 - RunnableConfig: tags and metadata
# Run prompt: "Tell a one-line joke about penguins."

from langchain.chat_models import init_chat_model
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate


class Logger(BaseCallbackHandler):
    """A callback: LangChain calls these methods while the chain runs."""

    def on_chat_model_start(self, serialized, messages, *, tags=None,
                            metadata=None, **kwargs):
        print("model start | tags:", tags, "| user:", metadata.get("user_id"))

    def on_llm_end(self, response, **kwargs):
        print("model end   | chars:", len(response.generations[0][0].text))


prompt = ChatPromptTemplate.from_template("Tell a one-line joke about {topic}.")
model = init_chat_model("anthropic:claude-haiku-5-5")
chain = prompt | model | StrOutputParser()

config = {
    "run_name": "joke-chain",        # a name for this run
    "tags": ["demo", "section-4"],   # labels to filter by later
    "metadata": {"user_id": "ana"},  # any extra data about the run
    "callbacks": [Logger()],         # code that runs on events
}
print(chain.invoke({"topic": "penguins"}, config=config))
