from memory import get_preference, set_preference
from tools import handle_tool
import speech_recognition as sr
import pyttsx3
from ollama import chat

engine = pyttsx3.init()

voices = engine.getProperty("voices")
engine.setProperty("voice", voices[2].id)  # Zira voice
engine.setProperty("rate", 180)

recognizer = sr.Recognizer()

print("Hello Boss. Voice Sweety is ready.")
print("Say 'exit' to stop.\n")

while True:
    with sr.Microphone() as source:
        print("Listening...")

        recognizer.adjust_for_ambient_noise(source, duration=1)

        audio = recognizer.listen(source)

    try:
        user_text = recognizer.recognize_google(audio)
        print("DEBUG:", user_text)
        text_lower = user_text.lower()

        # =========================
        # MEMORY SAVE
        # =========================

        if "my favorite food is" in text_lower:

            food = user_text.split("is", 1)[1].strip()

            set_preference("favorite_food", food)

            reply = (
                f"Okay Boss, I'll remember that your favorite food is {food}."
            )

            print(f"\nSweety: {reply}\n")

            engine.say(reply)
            engine.runAndWait()

            continue

        # =========================
        # MEMORY RECALL
        # =========================

        if "what is my favorite food" in text_lower:

            food = get_preference("favorite_food")

            if food:
                reply = f"Your favorite food is {food}, Boss."
            else:
                reply = "I don't know your favorite food yet, Boss."

            print(f"\nSweety: {reply}\n")

            engine.say(reply)
            engine.runAndWait()

            continue

        # =========================
        # TOOL CHECK
        # =========================

        tool_result = handle_tool(user_text)

        if tool_result:
            print(f"\nSweety (Tool): {tool_result}\n")

            engine.say(tool_result)
            engine.runAndWait()

            continue

        # =========================
        # EXIT
        # =========================

        print(f"\nBoss: {user_text}")

        if text_lower == "exit":

            engine.say("Goodbye Boss")

            engine.runAndWait()

            break

        # =========================
        # AI CHAT
        # =========================

        response = chat(
            model="qwen3:8b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Sweety, a female AI assistant. "
                        "Always call the user Boss."
                    ),
                },
                {
                    "role": "user",
                    "content": user_text,
                },
            ],
        )

        reply = response["message"]["content"]

        print(f"\nSweety: {reply}\n")

        engine.say(reply)

        engine.runAndWait()

    except Exception as e:
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Details: {repr(e)}")