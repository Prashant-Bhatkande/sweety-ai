from ollama import chat

FAST_MODEL = "phi4-mini"
SMART_MODEL = "qwen3:8b"



def ask_fast(messages):

    print("FAST MODEL CALLED")

    response = chat(

        model=FAST_MODEL,

        messages=messages,

        options={

            "temperature": 0.15,

            "num_predict": 30,

            "top_k": 30,

            "top_p": 0.85,

            "repeat_penalty": 1.2,

            "stop": [

                "\n\n",
                "Boss:",
                "User:",
                "Assistant:"

            ]

        }

    )

    text = response.message.content.strip()

    if "." in text:
        text = text.split(".")[0] + "."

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