import json
from ollama import chat

DETECT_PROMPT = """You are a language detector.

Given a message, respond ONLY with valid JSON. No explanation, no markdown.

If the message is in Hindi or Hinglish (Hindi written in English letters):
{"language": "hi"}

If the message is in English:
{"language": "en"}

Examples:
"what is the weather" -> {"language": "en"}
"mera naam kya hai" -> {"language": "hi"}
"kal mujhe yaad dilana" -> {"language": "hi"}
"open youtube" -> {"language": "en"}
"youtube kholo" -> {"language": "hi"}
"hello sweety" -> {"language": "en"}
"sweety sun" -> {"language": "hi"}"""


from langdetect import detect

def detect_language(text):
    try:
        lang = detect(text)

        if lang == "hi":
            return "hi"

        return "en"

    except:
        return "en"


def get_language_instruction(language):
    if language == "hi":
        return """

IMPORTANT LANGUAGE RULE:

Boss is speaking Hindi/Hinglish.

You MUST reply ONLY in Hindi or Hinglish.

Do NOT reply in English.

Even if your default language is English,
your entire response must be Hindi/Hinglish.

Examples:

Boss: mera naam kya hai
Sweety: Boss, mujhe yaad hai...

Boss: kaise ho
Sweety: Main bilkul theek hoon Boss...

Boss: youtube kholo
Sweety: Theek hai Boss, YouTube khol rahi hoon.

"""
    return """

IMPORTANT LANGUAGE RULE:

Boss is speaking English.

Reply only in English.

"""