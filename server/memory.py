import json
import os

MEMORY_FILE = "memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return []


def save_memory(role, text):
    data = load_memory()

    data.append({
        "role": role,
        "text": text
    })

    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=2)


def find_memory(keyword):
    data = load_memory()
    results = []

    for item in data:
        if keyword.lower() in item["text"].lower():
            results.append(item["text"])

    return results