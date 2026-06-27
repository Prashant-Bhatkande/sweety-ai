from memory import get_preference, set_preference, load_memory

def detect_memory_intent(user_text):
    print("MEMORY CHECK (keyword)")
    text = user_text.lower().strip()
    save_patterns = ["remember", "yaad rakho", "mera", "my name is", "my favorite", "i like", "i love", "i prefer", "main", "mujhe pasand"]
    recall_patterns = ["who am i", "what is my", "mera naam", "mera favorite", "what do you know", "what do you remember", "kya yaad hai", "kya hai mera", "batao mera"]
    recall_all_patterns = ["what do you know about me", "what do you remember about me", "tell me everything", "sab batao", "sab kuch batao", "what have you saved", "kya kya yaad hai"]

    if any(p in text for p in save_patterns):
        if "name is" in text or "naam" in text:
            return {"action": "save", "key": "name", "value": text.replace("my name is", "").replace("mera naam", "").strip()}
        if "favorite color" in text or "pasand ka rang" in text:
            return {"action": "save", "key": "favorite_color", "value": text.replace("my favorite color is", "").replace("mera pasand ka rang", "").strip()}
        if "favorite food" in text or "pasand ka khana" in text:
            return {"action": "save", "key": "favorite_food", "value": text.replace("my favorite food is", "").replace("mera pasand ka khana", "").strip()}
        if "favorite game" in text or "pasand ka game" in text:
            return {"action": "save", "key": "favorite_game", "value": text.replace("my favorite game is", "").replace("mera pasand ka game", "").strip()}
        words = text.split()
        if "is" in words:
            idx = words.index("is")
            key = " ".join(words[:idx]).replace("my", "").replace("remember", "").replace("that", "").strip()
            value = " ".join(words[idx+1:]).strip()
            if key and value:
                return {"action": "save", "key": key.replace(" ", "_"), "value": value}
        return {"action": "save", "key": "note", "value": text}

    if any(p in text for p in recall_all_patterns):
        return {"action": "recall_all"}

    if any(p in text for p in recall_patterns):
        if "name" in text or "naam" in text:
            return {"action": "recall", "key": "name"}
        if "color" in text or "rang" in text:
            return {"action": "recall", "key": "favorite_color"}
        if "food" in text or "khana" in text:
            return {"action": "recall", "key": "favorite_food"}
        if "game" in text:
            return {"action": "recall", "key": "favorite_game"}
        return {"action": "recall", "key": "name"}

    return {"action": "none"}

def handle_memory(user_text):
    intent = detect_memory_intent(user_text)
    action = intent.get("action", "none")
    if action == "save":
        key = intent.get("key", "").strip()
        value = intent.get("value", "").strip()
        if key and value:
            set_preference(key, value)
            label = key.replace("_", " ")
            return f"Got it Boss, I'll remember your {label} is {value}."
        return "I didn't understand what to remember, Boss."
    if action == "recall":
        key = intent.get("key", "").strip()
        if key:
            value = get_preference(key)
            label = key.replace("_", " ")
            if value:
                return f"Your {label} is {value}, Boss."
            else:
                return f"I don't know your {label} yet, Boss."
        return "What should I recall, Boss?"
    if action == "recall_all":
        memory = load_memory()
        prefs = memory.get("preferences", {})
        if not prefs:
            return "I don't have anything saved about you yet, Boss."
        facts = ", ".join(f"{k.replace('_', ' ')} is {v}" for k, v in prefs.items())
        return f"Here's what I know about you Boss — {facts}."
    return None
