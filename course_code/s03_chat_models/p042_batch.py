# Prompt #42 - batch() and max_concurrency
# Run prompts: "Capital of Spain? One word." ... for five countries

import time

from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")
countries = ["Spain", "Italy", "Japan", "Peru", "Kenya"]
questions = [f"Capital of {country}? One word." for country in countries]

start = time.perf_counter()
# batch() sends them all; max_concurrency limits how many run at the same time
answers = model.batch(questions, config={"max_concurrency": 3})

for country, answer in zip(countries, answers):
    print(f"{country:<6} {answer.text}")
print(f"{len(answers)} answers in {time.perf_counter() - start:.1f} s")
