"""Prints a streamed answer as it arrives. Start Prompt #236 or #237 first.

Run: python course_code\s15_production\stream_client.py /chat/stream
"""
import sys

import httpx

path = sys.argv[1] if len(sys.argv) > 1 else "/chat/stream"
question = "Do you have Dune? And where is order 1042?"
with httpx.stream("POST", f"http://127.0.0.1:8000{path}", timeout=60,
                  json={"message": question}) as response:
    for text in response.iter_text():
        print(text, end="", flush=True)
print()
