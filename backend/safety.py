import speech_recognition as sr
import asyncio
import edge_tts
import playsound
import os
SPEECH_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "confirm_speech.mp3")

# ─────────────────────────────────────────────
# Actions that require Boss confirmation
# ─────────────────────────────────────────────
DANGEROUS_ACTIONS = [
    "shutdown",
    "restart",
    "sleep",
    "delete",
    "remove",
    "format",
    "uninstall",
    "kill",
    "terminate",
]

VOICE = "hi-IN-SwaraNeural"


# ─────────────────────────────────────────────
# Internal speak — same as voice_sweety.py
# ─────────────────────────────────────────────
import time

import ctypes

import pygame

async def _speak(text):
    if os.path.exists(SPEECH_FILE):
        try:
            os.remove(SPEECH_FILE)
        except:
            pass
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(SPEECH_FILE)
    await asyncio.sleep(0.3)

    pygame.mixer.init()
    pygame.mixer.music.load(SPEECH_FILE)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        await asyncio.sleep(0.1)
    pygame.mixer.quit()
def speak(text):
    asyncio.run(_speak(text))


# ─────────────────────────────────────────────
# Listen for a single yes / no from Boss
# ─────────────────────────────────────────────
def listen_for_confirmation():
    """
    Listen once for Boss's voice response.
    Returns True if Boss says yes/haan/confirm/okay/sure/do it.
    Returns False if Boss says no/nahi/cancel/stop/don't.
    Returns None if nothing was heard or unclear.
    """
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print("Sweety is listening for confirmation...")
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=6)

        response = recognizer.recognize_google(audio).lower().strip()
        print(f"DEBUG confirmation heard: {response}")

        yes_words = ["yes", "haan", "ha", "okay", "ok", "sure", "do it",
                     "confirm", "go ahead", "karo", "theek hai", "bilkul"]
        no_words  = ["no", "nahi", "nope", "cancel", "stop", "mat karo",
                     "don't", "dont", "ruk", "rukja", "band karo"]

        if any(word in response for word in yes_words):
            return True
        if any(word in response for word in no_words):
            return False
        return None

    except Exception as e:
        print(f"Confirmation listen error: {repr(e)}")
        return None


# ─────────────────────────────────────────────
# Main confirmation function — call this before
# any dangerous action
# ─────────────────────────────────────────────
def confirm_action(action_description):
    """
    Ask Boss to confirm a dangerous action by voice.

    Usage:
        if confirm_action("shutdown the PC"):
            do_shutdown()
        # else: action is cancelled

    Returns True if Boss confirms, False if Boss cancels or no response.
    """
    # Ask Boss out loud
    question = f"Boss, are you sure you want me to {action_description}? Say yes or no."
    print(f"\nSweety: {question}\n")
    speak(question)

    # Listen for response
    result = listen_for_confirmation()

    if result is True:
        reply = f"Okay Boss, going ahead."
        print(f"Sweety: {reply}\n")
        speak(reply)
        return True

    elif result is False:
        reply = "Okay Boss, cancelling that."
        print(f"Sweety: {reply}\n")
        speak(reply)
        return False

    else:
        # Didn't hear a clear answer — cancel by default (safe choice)
        reply = "I didn't catch that Boss, cancelling to be safe."
        print(f"Sweety: {reply}\n")
        speak(reply)
        return False


# ─────────────────────────────────────────────
# Check if a command needs confirmation before
# running — call this before handle_tool
# ─────────────────────────────────────────────
def is_dangerous(user_text):
    """
    Returns True if the command contains a dangerous action keyword.
    """
    text_lower = user_text.lower()
    return any(word in text_lower for word in DANGEROUS_ACTIONS)