import speech_recognition as sr
import pyttsx3
from ollama import chat

WAKE_WORDS = [
    "hey sweety",
    "hey sweetie"
]

engine = pyttsx3.init()

voices = engine.getProperty("voices")
engine.setProperty("voice", voices[2].id)
engine.setProperty("rate", 180)

recognizer = sr.Recognizer()

print("Sweety is sleeping...")
print("Say 'Hey Sweety' to activate.\n")

while True:
    awake = False
    try:
        with sr.Microphone() as source:
            audio = recognizer.listen(source)

        text = recognizer.recognize_google(audio).lower()

        print("Heard:", text)

        matched = None

        for wake in WAKE_WORDS:
            if wake in text:
                matched = wake
                break

        if matched is None:
            continue
        awake=True

        command = text.replace(matched, "").strip()

        if command == "":
            engine.say("Yes Boss?")
            engine.runAndWait()

            with sr.Microphone() as source:
                print("Listening for command...")
                audio = recognizer.listen(source)

            command = recognizer.recognize_google(audio)

        print(f"\nBoss: {command}")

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
                    "content": command,
                },
            ],
        )

        reply = response["message"]["content"]

        print(f"\nSweety: {reply}\n")

        engine.say(reply)
        engine.runAndWait()

    except Exception:
        pass