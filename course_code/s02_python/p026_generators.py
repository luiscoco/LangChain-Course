# Prompt #26 - Generators and yield
# Run prompt: "Say hello in five languages, on one line."

import time

from langchain.chat_models import init_chat_model


# A function with yield is a generator: it gives values one at a time.
def words(sentence: str):
    for word in sentence.split():
        time.sleep(0.3)  # pretend each word takes time to arrive
        yield word


for word in words("Streaming shows the answer as it arrives"):
    print(word, end=" ", flush=True)
print()

# A generator remembers where it stopped; next() asks for one more value.
gen = words("one two")
print(next(gen), next(gen))

# model.stream() is a generator too: pieces arrive while the model writes.
model = init_chat_model("anthropic:claude-haiku-5-5")
for chunk in model.stream("Say hello in five languages, on one line."):
    print(chunk.text, end="|", flush=True)  # | shows where each piece ends
print()
