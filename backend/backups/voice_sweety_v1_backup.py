import speech_recognition as sr
import pyttsx3
from ollama import chat

engine = pyttsx3.init()

voices = engine.getProperty("voices")
engine.setProperty("voice", voices[2].id)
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

        print(f"\nBoss: {user_text}")

        if user_text.lower() == "exit":
            engine.say("Goodbye Boss")
            engine.runAndWait()
            break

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
        print("Error:", e)