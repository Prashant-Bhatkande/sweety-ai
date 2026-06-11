import os
import asyncio
import time
import speech_recognition as sr
import edge_tts
import pygame
pygame.mixer.init()
from brain import ask_fast, ask_smart
from ollama import chat

from memory import get_preference, set_preference
from memory_engine import handle_memory
from tools import handle_tool
from language import detect_language, get_language_instruction
from access_control import is_boss, is_enrolled, enroll_boss
from screen import handle_screen, start_screen_watcher

VOICE = "hi-IN-SwaraNeural"
SPEECH_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "speech.mp3")


def build_system_prompt():
    facts = []
    for key in ["favorite_color", "favorite_food", "favorite_game", "name"]:
        val = get_preference(key)
        if val:
            facts.append(f"- Boss's {key.replace('_', ' ')} is {val}")

    memory_block = ""
    if facts:
        memory_block = "\n\n## What you remember about Boss\n" + "\n".join(facts)

    return """You are Sweety.

Address the user as Boss.

Rules:
- Never show reasoning.
- Never output <think>.
- Reply naturally.
- Reply in one short sentence.
- Maximum 12 words.
- No emojis.
- No markdown.
- Output only the answer.
""" + memory_block

conversation_history = []


async def _speak(text):
    if os.path.exists(SPEECH_FILE):
        try:
            os.remove(SPEECH_FILE)
        except:
            pass

    start = time.time()
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(SPEECH_FILE)
    print(f"EDGE GENERATE: {time.time() - start:.2f}s")

    await asyncio.sleep(0.3)

    pygame.mixer.music.load(SPEECH_FILE)
    pygame.mixer.music.play()
    start_play = time.time()
    while pygame.mixer.music.get_busy():
        await asyncio.sleep(0.1)
    pygame.mixer.music.unload()
    print(f"PLAYBACK: {time.time() - start_play:.2f}s")


def speak(text):
    asyncio.run(_speak(text))


recognizer = sr.Recognizer()

recognizer.pause_threshold = 1.0
recognizer.non_speaking_duration = 0.5
recognizer.energy_threshold = 300
recognizer.dynamic_energy_threshold = True
if not is_enrolled():
    speak("Hello Boss. Before we begin, I need to learn your voice.")
    enroll_boss()

print("Hello Boss. Voice Sweety is ready.")
print("Say 'exit' to stop.\n")

start_screen_watcher()

while True:
    try:
       with sr.Microphone() as source:
        print("Listening...")

        recognizer.adjust_for_ambient_noise(
        source,
        duration=0.5
    )

        audio = recognizer.listen(
        source,
        timeout=None,
        phrase_time_limit=8
    )

        print("Audio captured.")

        user_text = recognizer.recognize_google(audio)
        print(f"\nBoss: {user_text}")
        print("STEP 1")

        text_lower = user_text.lower()

        print("STEP 2")
        if text_lower in ["how are you", "how r u"]:
           speak("I'm good, Boss.")
           continue

        if text_lower in ["thanks", "thank you"]:
            speak("Anytime, Boss.")
            continue

        if text_lower in ["good night"]:
            speak("Sleep well, Boss.")
            continue

       

       if text_lower in [
           "hi",
           "hello",
           "hey",
           "hey sweety",
           "hey sweetie",
           "good morning",
           "good afternoon",
           "good evening",
]:
           reply = "Hey Boss."
 
           print(f"\nSweety: {reply}\n")

           speak(reply)

           continue

        # ─────────────────────────────────────
        # EXIT
        # ─────────────────────────────────────
       if text_lower == "exit":
            speak("Goodbye Boss.")
            break

        # ─────────────────────────────────────
        # LANGUAGE + ACCESS CONTROL
        # ─────────────────────────────────────
       lang           = detect_language(user_text)
       wav_bytes      = audio.get_wav_data()
       caller_is_boss = is_boss(wav_bytes, lang)

        # ─────────────────────────────────────
        # MEMORY — Boss only
        # ─────────────────────────────────────
       print("CHECKING MEMORY")
       memory_keywords = [
            "remember", "favorite", "favourite",
            "my name", "what do you know", "what do you remember"
        ]
       if any(word in text_lower for word in memory_keywords):
            memory_reply = handle_memory(user_text)
            if memory_reply:
                if caller_is_boss:
                    print(f"\nSweety: {memory_reply}\n")
                    speak(memory_reply)
                continue

        # ─────────────────────────────────────
        # SCREEN ANALYSIS — Boss only
        # ─────────────────────────────────────
       print("CHECKING SCREEN")
       screen_reply = handle_screen(user_text)
       if screen_reply:
            if caller_is_boss:
                print(f"\nSweety (Screen): {screen_reply}\n")
                speak(screen_reply)
            continue  # <-- always skip AI chat for screen questions

        # ─────────────────────────────────────
        # TOOLS — Boss only
        # ─────────────────────────────────────
       print("CHECKING TOOLS")
       tool_keywords = [
            "open", "run", "youtube", "chrome", "browser",
            "vscode", "vs code", "folder", "desktop",
            "shutdown", "restart", "sleep",        # <-- dangerous actions added
            "band karo", "restart karo", "sula do" # <-- Hindi tool keywords
        ]
       if any(word in text_lower for word in tool_keywords):
            tool_result = handle_tool(user_text)
            if tool_result:
                if caller_is_boss:
                    print(f"\nSweety (Tool): {tool_result}\n")
                    speak(tool_result)
                continue  # <-- always skip AI chat for tool intents

        # ─────────────────────────────────────
        # AI CHAT — open to everyone
        # ─────────────────────────────────────
       print("STARTING AI")
       conversation_history.append({
            "role": "user",
            "content": user_text,
        })

       if len(conversation_history) > 6:
            conversation_history = conversation_history[-6:]

       system_prompt = build_system_prompt() + get_language_instruction(lang)

       start = time.time()

       reply = ask_fast([
    {"role": "system", "content": system_prompt},
    *conversation_history[-2:],
])

       print(f"RAW REPLY: {repr(reply)}")
       print(f"TEXT LENGTH: {len(reply)}")
       print(f"OLLAMA TIME: {time.time() - start:.2f}s")

       if not reply or not reply.strip():
         reply = "Hello Boss."

       conversation_history.append({
    "role": "assistant",
    "content": reply,
})

       print(f"\nSweety: {reply}\n")

       if reply.strip():
         speak(reply)

    except Exception as e:
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Details: {repr(e)}")