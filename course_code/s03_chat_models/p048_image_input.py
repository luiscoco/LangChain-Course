# Prompt #48 - Sending an image with content blocks
# Needs shop_sign.png next to this file (it is in the course download).
# Run prompt: "What does this sign say? At what time does the shop close on Saturday?"

import base64
from pathlib import Path

from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage

image_file = Path(__file__).with_name("shop_sign.png")
image_data = base64.b64encode(image_file.read_bytes()).decode()

message = HumanMessage(content=[
    {"type": "text", "text": "What does this sign say? "
                             "At what time does the shop close on Saturday?"},
    {"type": "image", "base64": image_data, "mime_type": "image/png"},
    # an image on the web works too: {"type": "image", "url": "https://..."}
])

model = init_chat_model("anthropic:claude-haiku-5-5")
print(model.invoke([message]).text)
