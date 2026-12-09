# Prompt #40 - timeout and max_retries
# Run prompts: "Write a long story about a dragon." (too little time) and "Say OK."

from langchain.chat_models import init_chat_model

# timeout: seconds to wait for an answer. max_retries: extra attempts after an error.
impatient = init_chat_model("anthropic:claude-haiku-5-5",
                            timeout=0.01, max_retries=0)

try:
    impatient.invoke("Write a long story about a dragon.")
except Exception as error:
    print("Failed:", type(error).__name__)

patient = init_chat_model("anthropic:claude-haiku-5-5",
                          timeout=60, max_retries=3)
print("Answer:", patient.invoke("Say OK.").text)
