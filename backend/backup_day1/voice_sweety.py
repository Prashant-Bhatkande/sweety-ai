import os
import asyncio
import speech_recognition as sr
import edge_tts
import pygame

pygame.mixer.init()

from brain import ask_fast          # removed unused ask_smart, chat
from memory import get_preference, set_preference
from memory_engine import handle_memory
from tools import handle_tool
from language import detect_language, get_language_instruction
from access_control import is_boss, is_enrolled, enroll_boss
from screen import handle_screen, start_screen_watcher
from planner import create_plan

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

    return """
You are Sweety.

Identity:
- Your name is Sweety.
- Address user as Boss.
- Never invent identities.
- Never say you are another AI.
- Never call yourself doctor.
- Never act romantic.
- Never flirt.
- Never use emojis.
- Never say love you.
- You are female.
- Use feminine grammar.
- Never call Boss angel.

Language:
- Always reply in Boss language.
- Hindi → reply Hindi.
- English → reply English.
- Never refuse Hindi.
- Never say you cannot speak Hindi.

Conversation:
- Reply clearly and realistically.
- Maximum 8 words.
- Keep personality calm.
- Do not exaggerate.

Behavior:
- Greeting → Hey Boss.
- Creator → Boss is building me.
- Boss → My Boss is the person whose voice I trust.

Output:
Only reply.
""" + memory_block

conversation_history = []
last_topic = ""
last_plan = []

# Reuse a single event loop instead of asyncio.run() each time
_loop = asyncio.new_event_loop()
asyncio.set_event_loop(_loop)

async def _speak(text):
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        communicate = edge_tts.Communicate(text, VOICE, rate="+20%")
        await communicate.save(SPEECH_FILE)
        pygame.mixer.music.load(SPEECH_FILE)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()
        await asyncio.sleep(0.2)
        if os.path.exists(SPEECH_FILE):
            os.remove(SPEECH_FILE)
    except Exception as e:
        print("VOICE ERROR:", repr(e))

def speak(text):
    _loop.run_until_complete(_speak(text))   # reuse loop, no asyncio.run() overhead

recognizer = sr.Recognizer()
recognizer.pause_threshold = 1.0
recognizer.energy_threshold = 300

if not is_enrolled():
    speak("Hello Boss. Before we begin, I need to learn your voice.")
    enroll_boss()

print("Hello Boss. Voice Sweety is ready. Say 'exit' to stop.\n")
start_screen_watcher()

while True:
    try:
        with sr.Microphone() as source:
            print("Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=None, phrase_time_limit=8)
            print("Audio captured.")

            user_text = recognizer.recognize_google(audio)
            text_lower = user_text.lower().strip().replace("sweetie", "sweety")
            print(f"\nBoss: {user_text}")

            # HARD HINDI CHECK
            if any(p in text_lower for p in [
                "kya tumhen hindi", "kya tum hindi", "can you speak hindi"
            ]):
                reply = "Haan Boss. Main Hindi mein baat kar sakti hoon."
                print(f"\nSweety: {reply}\n")
                speak(reply)
                continue

            # STOP SPEAKING
            if any(x in text_lower for x in ["stop", "stop speaking", "shut up"]):
                pygame.mixer.music.stop()
                print("\nSweety stopped.\n")
                continue

            # QUICK REPLIES
            quick_replies = {
                "hey sweety": "Hey Boss.",
                "hey sweetie": "Hey Boss.",
                "hello sweety": "Hey Boss.",
                "what's your name": "My name is Sweety.",
                "what is your name": "My name is Sweety.",
                "tumhara naam kya hai": "My name is Sweety.",
                "who made you": "Boss is building me.",
                "who created you": "Boss is building me.",
                "who is your boss": "My Boss is the voice I trust.",
                "i am your boss": "My Boss is the voice I trust.",
                "kya tum hindi mein baat kar sakti ho": "Haan Boss. Main Hindi mein baat kar sakti hoon.",
                "how are you": "I am good Boss.",
                "how r u": "I am good Boss.",
                "thanks": "Anytime Boss.",
                "thank you": "Anytime Boss.",
            }
            if text_lower in quick_replies:
                speak(quick_replies[text_lower])
                continue

            # CONTINUE PREVIOUS TASK  (single, correct block)
            elif text_lower == "continue":

                if last_plan:

                  speak("Boss, continuing.")

                  print("\nPLAN:",last_plan)

                  if ("Open requested app"in last_plan):

                   handle_tool("open youtube"
            )

                  speak("Task resumed."
            )

                else:

                    speak(
            "No previous task."
        )

                continue                    # always skip to next loop iteration

            if text_lower == "exit":
                speak("Goodbye Boss.")
                break

            # CONTEXTUAL HANDLING
            lang = detect_language(user_text)
            if any(x in text_lower for x in [
                "kya", "tum", "hai", "ho", "kar sakti", "mera", "mujhe"
            ]):
                lang = "hi"

            wav_bytes = audio.get_wav_data()
            caller_is_boss = is_boss(wav_bytes, lang)
            handled = False

            # Memory
            if any(w in text_lower for w in ["remember", "favorite", "my name", "who am i"]):
                reply = handle_memory(user_text)
                if caller_is_boss and reply:
                    speak(reply)
                    handled = True

            # Screen
            elif (screen_reply := handle_screen(user_text)):
                if caller_is_boss:
                    speak(screen_reply)
                    handled = True

            # Tool + Planner
            elif any(
                w in text_lower
                for w in [
                    "open",
                    "run",
                    "youtube",
                    "shutdown",
                    "search",
                    "send"
                ]
            ):

                plan = create_plan(
                    user_text
                )

                if plan:

                    last_plan = plan

                    print(
                        "\nPLAN:",
                        plan
                    )

                    speak(
                        "Boss, plan ready."
                    )

                if caller_is_boss:

                    tool_res = handle_tool(
                        user_text
                    )

                    if tool_res:

                        print(
                            f"\nSweety: {tool_res}"
                        )

                        speak(
                            tool_res
                        )

                else:

                    speak(
                        "Only Boss can execute."
                    )

                handled = True

            # AI CHAT FALLBACK
            if not handled:
                if len(user_text.split()) > 3:
                    last_topic = user_text

                content = (
                    f"Continue previous topic. Current topic: {last_topic}"
                    if text_lower in ["more", "tell more", "continue"]
                    else user_text
                )
                conversation_history.append({"role": "user", "content": content})
                conversation_history = conversation_history[-6:]   # unified trim

                system_prompt = (
                    build_system_prompt()
                    + get_language_instruction(lang)
                    + f"\nCurrent topic: {last_topic}"
                )
                if lang == "hi":
                    system_prompt += "\nReply ONLY in natural Hindi. Use female tone."

                reply = ask_fast([
                    {"role": "system", "content": system_prompt},
                    *conversation_history
                ])
                conversation_history.append({"role": "assistant", "content": reply})
                print(f"\nSweety: {reply}\n")
                speak(reply)

    except sr.UnknownValueError:
        continue
    except Exception as e:
        print(f"Loop error: {e}")
