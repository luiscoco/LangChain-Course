# Prompt #52 - Few-shot examples in a prompt
# Run prompt: "fast", after two examples of opposites

from langchain.chat_models import init_chat_model
from langchain_core.prompts import (ChatPromptTemplate,
                                    FewShotChatMessagePromptTemplate)

# Examples show the model what you want, better than describing it.
examples = [
    {"input": "happy", "output": "sad"},
    {"input": "tall", "output": "short"},
]
example_prompt = ChatPromptTemplate.from_messages([
    ("human", "{input}"),
    ("ai", "{output}"),
])
few_shot = FewShotChatMessagePromptTemplate(
    examples=examples,
    example_prompt=example_prompt,
)

prompt = ChatPromptTemplate.from_messages([
    ("system", "Give the opposite of the word. One word only."),
    few_shot,  # becomes: human/ai, human/ai
    ("human", "{word}"),
])

messages = prompt.invoke({"word": "fast"})
for message in messages.to_messages():
    print(f"{message.type:<6} {message.text}")

model = init_chat_model("anthropic:claude-haiku-5-5")
print("answer", model.invoke(messages).text)
