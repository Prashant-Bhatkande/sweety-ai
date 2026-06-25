import json
from brain import ask_fast  # <-- was ask_brain
from memory import get_preference, set_preference, load_memory, save_memory

INTENT_PROMPT = """
You are a JSON API.

You MUST respond with ONLY valid JSON.

Never explain. Never chat. Never answer the user's question.
Never add markdown. Never add text before or after JSON.

Valid responses:

{"action":"save","key":"favorite_food","value":"pizza"}
{"action":"recall","key":"favorite_food"}
{"action":"recall_all"}
{"action":"none"}

User message:
"""

def detect_memory_intent(user_text):
    print("MEMORY CHECK")
    try:
        raw = ask_fast([  # <-- was ask_brain
            {"role": "system", "content": INTENT_PROMPT},
            {"role": "user", "content": user_text},
        ])
        print("MEMORY RAW:", raw)
        return json.loads(raw)
    except Exception as e:
        print("MEMORY ERROR:", e)
        return {"action": "none"}


def handle_memory(user_text):
    intent = detect_memory_intent(user_text)
    action = intent.get("action", "none")

    if action == "save":
        key   = intent.get("key",   "").strip()
        value = intent.get("value", "").strip()
        if key and value:
            set_preference(key, value)
            label = key.replace("_", " ")
            return f"Got it Boss, I'll remember your {label} is {value}."
        return None

    if action == "recall":
        key = intent.get("key", "").strip()
        if key:
            value = get_preference(key)
            label = key.replace("_", " ")
            if value:
                return f"Your {label} is {value}, Boss."
            else:
                return f"I don't know your {label} yet, Boss."
        return None

    if action == "recall_all":
        memory = load_memory()
        prefs  = memory.get("preferences", {})
        if not prefs:
            return "I don't have anything saved about you yet, Boss."
        facts = ", ".join(
            f"{k.replace('_', ' ')} is {v}" for k, v in prefs.items()
        )
        return f"Here's what I know about you Boss — {facts}."

    return None