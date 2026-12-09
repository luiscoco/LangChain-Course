# Prompt #28 - async def and await
# Run prompt: "What is LangChain? Answer in one sentence."

import asyncio

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")


# async def makes a coroutine: a function that can pause while it waits.
async def ask_model(question: str) -> str:
    reply = await model.ainvoke(question)  # pause here until the model answers
    return reply.text


async def main():
    answer = await ask_model("What is LangChain? Answer in one sentence.")
    print(answer)


asyncio.run(main())  # starts the event loop and runs main()
