import json
from config import MEMORY_FILE


def load_memory():
    try:
        with open(MEMORY_FILE, "r") as file:
            return json.load(file)
    except:
        return {
            "owner": {"name": "Boss"},
            "preferences": {},
            "projects": {}
        }


def save_memory(memory):
    with open(MEMORY_FILE, "w") as file:
        json.dump(memory, file, indent=4)


def get_preference(key):
    memory = load_memory()
    return memory.get("preferences", {}).get(key)


def set_preference(key, value):
    memory = load_memory()

    if "preferences" not in memory:
        memory["preferences"] = {}

    memory["preferences"][key] = value

    save_memory(memory)