# Prompt #45 - GenericFakeChatModel for free runs
# No API key needed.

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

# A fake model plays back the answers you give it, in order.
model = GenericFakeChatModel(messages=iter([
    AIMessage("Hello! I am a fake model."),
    AIMessage("I answer in order, whatever you ask."),
]))

print(model.invoke("Who are you?").text)
print(model.invoke("What is 2 + 2?").text)

try:
    model.invoke("One more?")
except StopIteration:
    print("No answers left.")
