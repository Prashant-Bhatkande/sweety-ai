from ollama import chat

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