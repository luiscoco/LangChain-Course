# Prompt #29 - asyncio.run and asyncio.gather
# Run prompts: "Capital of Spain?", "Capital of Italy?", "Capital of Japan?"

import asyncio
import time

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")
questions = ["Capital of Spain?", "Capital of Italy?", "Capital of Japan?"]


async def main():
    start = time.perf_counter()
    # ainvoke is the async version of invoke; gather runs all three at once.
    answers = await asyncio.gather(*(model.ainvoke(q) for q in questions))
    for question, answer in zip(questions, answers):
        print(f"{question:<18} {answer.text}")
    print(f"{len(questions)} calls in {time.perf_counter() - start:.1f} s")


asyncio.run(main())
