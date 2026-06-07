from ollama import chat
from memory import set_preference, get_preference
conversation = [
    {
        "role": "system",
        "content": (
            "You are Sweety, a female AI assistant. "
            "Always call the user Boss. "
            "Be friendly, helpful and natural."
        ),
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

    conversation.append(
        {
            "role": "user",
            "content": user_input,
        }
    )

    response = chat(
        model="qwen3:8b",
        messages=conversation,
    )

    assistant_reply = response["message"]["content"]

    print("\nSweety:", assistant_reply)
    print()

    conversation.append(
        {
            "role": "assistant",
            "content": assistant_reply,
        }
    )