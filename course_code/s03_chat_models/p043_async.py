# Prompt #43 - ainvoke and astream
# Run prompts: "Say hi in Italian.", "Count from 1 to 5." and "2 + 2?" / "3 + 3?"

import asyncio

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")


async def main():
    response = await model.ainvoke("Say hi in Italian.")  # async invoke
    print(response.text)

    async for chunk in model.astream("Count from 1 to 5."):  # async stream
        print(chunk.text, end="", flush=True)
    print()

    answers = await model.abatch(["2 + 2?", "3 + 3?"])  # async batch
    print([answer.text for answer in answers])


asyncio.run(main())
