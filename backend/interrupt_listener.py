import speech_recognition as sr
from tts import stop_speaking

STOP_WORDS = [
    "stop",
    "shut up",
    "ruk",
    "bas",
    "chup"
]

running = False


def monitor():

    global running
    running = True

    r = sr.Recognizer()

    while running:

        try:

            with sr.Microphone() as s:

                audio = r.listen(
                    s,
                    timeout=1,
                    phrase_time_limit=2
                )

            text = r.recognize_google(audio).lower()

            if any(
                w in text
                for w in STOP_WORDS
            ):

                stop_speaking()

        except:
            pass


def start_interrupt():

    import threading

    threading.Thread(
        target=monitor,
        daemon=True
    ).start()


def stop_interrupt():

    global running
    running = False