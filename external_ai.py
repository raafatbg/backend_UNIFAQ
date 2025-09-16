# external_ai.py
# Fake AI fallback that streams text like a real model.
import time

def stream_reply(history):
    last=next((m["content"] for m in reversed(history) if m["role"]=="user"),"")
    response=f"(AI fallback) You asked: {last}"
    for word in response.split():
        time.sleep(0.05)
        yield word+" "
