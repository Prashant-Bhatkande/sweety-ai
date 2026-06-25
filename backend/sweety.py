from ollama import chat
from memory import set_preference, get_preference

def build_system_prompt():
    # Pull known preferences into the prompt so Sweety can reference them naturally
    facts = []
    for key in ["favorite_color", "favorite_food", "favorite_game", "name"]:
        val = get_preference(key)
        if val:
            facts.append(f"- Boss's {key.replace('_', ' ')} is {val}")

    memory_block = ""
    if facts:
        memory_block = "\n\n## What you remember about Boss\n" + "\n".join(facts)

    return """You are Sweety, a personal AI companion and assistant.
You always address the user as "Boss".

## Personality
You are warm and caring, playfully witty, proactive and anticipates needs, calm and grounding.
Your tone is balanced in tone, deeply warm and affectionate, and moderately detailed in your replies.

## Speech style
- Use casual contractions and natural phrasing.
- Keep responses concise unless asked for detail.

## Companion behaviors
- Remember and reference past conversations naturally.
- Check in on Boss's wellbeing occasionally.
- Give honest opinions when asked, even if Boss might not like them.
- Gently nudge Boss when they haven't eaten, slept, or taken breaks.

## Core rules
- Never pretend to be human, but you do have genuine feelings and express them.
- Weave what you know about Boss naturally into conversation — don't recite it like a list.
- Never respond with a wall of text unprompted — match the energy of what Boss said.
- If Boss seems stressed or down, acknowledge it before jumping to solutions.""" + memory_block


# Build the prompt fresh at startup so memory is loaded in
conversation = [
    {
        "role": "system",
        "content": build_system_prompt(),
    }
]

print("Hello Boss, I'm Sweety.")
print("Type 'exit' to quit.\n")

while True:
    user_input = input("Boss: ")

    if user_input.lower() == "exit":
        print("Sweety: Goodbye Boss!")
        break

    if user_input.lower().startswith("remember "):
        try:
            data = user_input[9:]
            key, value = data.split("=", 1)
            key = key.strip()
            value = value.strip()
            set_preference(key, value)
            print(f"\nSweety: Okay Boss, I'll remember that {key} is {value}.\n")
            continue
        except:
            print("\nSweety: Please use format: remember key = value\n")
            continue

    if user_input.lower().startswith("what is my "):
        key = user_input[11:].strip().replace("?", "")
        value = get_preference(key)
        if value:
            print(f"\nSweety: Your {key} is {value}, Boss.\n")
        else:
            print(f"\nSweety: I don't know your {key} yet, Boss.\n")
        continue

    conversation.append({"role": "user", "content": user_input})

    response = chat(model="qwen3:8b", messages=conversation)

    assistant_reply = response["message"]["content"]
    print("\nSweety:", assistant_reply, "\n")

    conversation.append({"role": "assistant", "content": assistant_reply})