from ollama import chat

FAST_MODEL = "phi4-mini"
SMART_MODEL = "qwen3:8b"


def ask_fast(messages):
    print("FAST MODEL CALLED")

    response = chat(
        model=FAST_MODEL,
        messages=messages,
        
            options={
    "temperature": 0.2,
    "num_predict": 20,
    "top_k": 20,
    "top_p": 0.8,

}
        
    )

    text = response.message.content.strip()

    print("RAW REPLY:", repr(text))

    return text


def ask_smart(messages):
    print("SMART MODEL CALLED")

    response = chat(
        model=SMART_MODEL,
        messages=messages,
    )

    reply = response["message"]["content"]

    if "</think>" in reply:
        reply = reply.split("</think>")[-1].strip()

    return reply


def ask_brain(messages):
    return ask_smart(messages)