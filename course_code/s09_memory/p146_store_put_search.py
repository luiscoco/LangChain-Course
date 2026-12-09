# Prompt #146 - InMemoryStore: put and search
# Run this file to see how a store saves and finds data,
# then let a real model use what it found.

from langchain.chat_models import init_chat_model
from langgraph.store.memory import InMemoryStore

store = InMemoryStore()

# put(namespace, key, value): a namespace is like a folder path,
# the key is like a file name, and the value is a dict.
store.put(("memories", "ana"), "diet", {"text": "Vegetarian", "topic": "food"})
store.put(("memories", "ana"), "pet", {"text": "A cat, Miso", "topic": "life"})
store.put(("memories", "leo"), "diet", {"text": "Loves steak", "topic": "food"})

print("get:", store.get(("memories", "ana"), "diet").value)

print("everything about ana:")
for item in store.search(("memories", "ana")):
    print(f"  {item.key}: {item.value['text']}")

print("food, for every user:")
for item in store.search(("memories",), filter={"topic": "food"}):
    print(f"  {item.namespace[-1]}: {item.value['text']}")

store.put(("memories", "ana"), "diet", {"text": "Vegan", "topic": "food"})
print("after a new put:", store.get(("memories", "ana"), "diet").value)
store.delete(("memories", "ana"), "pet")
print("keys left for ana:", [i.key for i in store.search(("memories", "ana"))])

# What the store finds becomes context for the model (more in Lecture 73):
facts = [item.value["text"] for item in store.search(("memories", "ana"))]
model = init_chat_model("anthropic:claude-haiku-5-5")
question = f"Facts about Ana: {facts}. Suggest one dinner for her, in one line."
reply = model.invoke(question)
print("model:", reply.text)
