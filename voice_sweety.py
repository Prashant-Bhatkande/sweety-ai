# ─────────────────────────────────────────────────────────────────────────────
# voice_sweety.py — Sweety voice pipeline — WITH SMART MEMORY
# ═══════════════════════════════════════════════════════════════════════════════
# NEW: Smart Memory — remembers conversations, reminders, facts
# FIXED: Microphone, timeout, wake word, error handling
# ─────────────────────────────────────────────────────────────────────────────

import os
import ast
import time
import random
import operator
import threading
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

import speech_recognition as sr
import winsound

from tts import speak, stop_speaking
from brain import ask_fast
from memory import get_preference
from memory_engine import handle_memory
from tools import handle_tool
from language import detect_language
from access_control import is_boss, is_enrolled, enroll_boss
from screen import handle_screen, start_screen_watcher
from search import handle_search, is_search_query
from interrupt import interrupt, reset
from interrupt_listener import start_interrupt

# ── Smart Memory Import ──
from smart_memory import (
    handle_smart_memory, add_reminder, learn_fact, save_interaction
)

# ── Smart Memory Helper Functions (defined here to avoid import issues) ──
def wants_smart_memory(text_lower):
    return any(w in text_lower for w in [
        "what did we talk about", "what were we discussing", "remember we talked about",
        "what did i do today", "what have i been doing",
        "do i have any reminders", "what are my reminders",
        "did i miss anything", "overdue reminders",
        "what do you know about", "tell me about",
        "remember when", "do you remember",
        "kya baat kar rahe the", "mera din kaisa raha",
        "kya yaad dilana hai", "kya reh gaya",
    ])

def wants_reminder(text_lower):
    return any(w in text_lower for w in ["remind me", "set a reminder", "yaad dilana"])

def wants_learn(text_lower):
    return any(w in text_lower for w in [
        "learn this", "remember this fact", "sweety learn", "sweety remember that",
        "my car is", "my name is", "my favorite", "this is my", "i have a"
    ])

# ─────────────────────────────────────────────
# State
# ─────────────────────────────────────────────
conversation_history = []
last_topic = ""
last_plan = []
current_task = {}
pending_command = None
paused_task = None
awake = False
last_command = ""
last_command_time = 0
waiting_confirmation = False

# ─────────────────────────────────────────────
# Wake / Sleep / Stop words
# ─────────────────────────────────────────────
WAKE_WORDS = [
    "hey sweety", "hello sweety", "wake up",
    "हे स्वीटी", "हे स्वीटी सुनो", "हेलो स्वीटी",
    "hi sweety", "hey sweetie",
    "hey swe", "hey sw", "hi swe",
]

SLEEP_WORDS = ["sleep", "go to sleep", "sleep sweety", "so jao", "sleep mode"]
STOP_WORDS = ["stop", "stop speaking", "stop sweety", "ruk", "bas", "chup", "band karo", "shut up", "shut up sweety"]

# ─────────────────────────────────────────────
# Time detection
# ─────────────────────────────────────────────
TIME_PHRASES_HI = [
    "kitne baje", "kya time hai", "kya waqt hai", "samay kya hai",
    "abhi kya time", "time batao", "time kya hua", "ghanta kya hua",
    "time bata do", "waqt bata", "abhi time", "kya hua samay",
    "kya baj rahe", "kitna baja", "baj gaye", "time dedo",
]

TIME_PHRASES_EN = [
    "what time", "what's the time", "whats the time", "time now",
    "current time", "tell me the time", "what is the time",
    "do you know the time", "got the time", "time please",
    "tell time", "check the time",
]

TIME_TOKENS_HI = {"baje", "samay", "waqt", "ghanta", "baja", "baj"}
TIME_TOKENS_EN = {"time", "clock", "hour", "o'clock", "oclock"}

# ─────────────────────────────────────────────
# Keyword triggers
# ─────────────────────────────────────────────
SENSITIVE_TOOL_WORDS = [
    "open", "run", "youtube", "shutdown", "search", "send",
    "delete", "close", "install", "type", "click", "start", "stop"
]

MEMORY_HINTS = [
    "remember", "favorite", "my name", "who am i", "mera naam", "yaad rakho"
]

# ─────────────────────────────────────────────
# Quick replies — instant, no AI needed
# ─────────────────────────────────────────────
QUICK_REPLIES = {
    "hey sweety": ("Hey Boss.", "en"),
    "hey sweetie": ("Hey Boss.", "en"),
    "hello sweety": ("Hey Boss.", "en"),
    "what's your name": ("My name is Sweety.", "en"),
    "what is your name": ("My name is Sweety.", "en"),
    "tumhara naam kya hai": ("Mera naam Sweety hai Boss.", "hi"),
    "who made you": ("Boss is building me.", "en"),
    "who created you": ("Boss is building me.", "en"),
    "who is your boss": ("My Boss is the voice I trust.", "en"),
    "i am your boss": ("My Boss is the voice I trust.", "en"),
    "kya tumhen hindi aati hai": ("Haan Boss. Main Hindi mein baat kar sakti hoon.", "hi"),
    "kya tum hindi mein baat kar sakti ho": ("Haan Boss. Main Hindi mein baat kar sakti hoon.", "hi"),
    "can you speak hindi": ("Yes Boss. I can speak Hindi.", "en"),
    "how are you": ("I am good Boss.", "en"),
    "how r u": ("I am good Boss.", "en"),
    "thanks": ("Anytime Boss.", "en"),
    "thank you": ("Anytime Boss.", "en"),
    "good morning": ("Good morning Boss!", "en"),
    "good night": ("Good night Boss!", "en"),
    "good afternoon": ("Good afternoon Boss!", "en"),
    "good evening": ("Good evening Boss!", "en"),
    "suprabhat": ("Suprabhat Boss!", "hi"),
    "shubh ratri": ("Shubh ratri Boss!", "hi"),
    "kaise ho": ("Main theek hoon Boss.", "hi"),
    "shukriya": ("Koi baat nahi Boss.", "hi"),
    "dhanyawad": ("Koi baat nahi Boss.", "hi"),
}

# ─────────────────────────────────────────────
# System prompt
# ─────────────────────────────────────────────
def build_system_prompt():
    facts = []
    for key in ["favorite_color", "favorite_food", "favorite_game", "name"]:
        val = get_preference(key)
        if val:
            facts.append(f"- Boss's {key.replace('_', ' ')} is {val}")

    memory_block = ""
    if facts:
        memory_block = "\nKnown facts:\n" + "\n".join(facts)

    return """You are Sweety, a female AI assistant.
Always call the user Boss.
Maximum 8 words per reply.
Never use emojis.
Never act romantic.
Output only the reply. Nothing else.
""" + memory_block

# ─────────────────────────────────────────────
# Recognizer Engine Configuration
# ─────────────────────────────────────────────
recognizer = sr.Recognizer()

# Easier detection for short confirmations
recognizer.energy_threshold = 200

recognizer.dynamic_energy_threshold = True

recognizer.dynamic_energy_adjustment_damping = 0.05
recognizer.dynamic_energy_ratio = 1.05

# FIXED: Longer pause threshold for better capture
recognizer.pause_threshold = 0.8
recognizer.non_speaking_duration = 0.5

def normalize_text(text):
    return (
        text.lower()
        .strip()
        .replace("sweetie", "sweety")
        .replace("  ", " ")
    )

def should_force_hindi(text_lower):
    return any(x in text_lower for x in [
        "kya", "tum", "hai", "ho", "kar sakti",
        "mera", "mujhe", "abhi", "batao"
    ])

def transcribe_single_lang(audio, lang_code):
    """Worker function to process single-language recognition."""
    try:
        text = recognizer.recognize_google(audio, language=lang_code)
        if text and text.strip():
            return lang_code, text.strip()
    except:
        pass
    return None

def transcribe_audio(audio):
    """Try both en-IN and hi-IN concurrently, pick best result."""
    candidates = []

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [
            executor.submit(transcribe_single_lang, audio, "en-IN"),
            executor.submit(transcribe_single_lang, audio, "hi-IN")
        ]
        for future in as_completed(futures):
            res = future.result()
            if res:
                candidates.append(res)

    if not candidates:
        raise sr.UnknownValueError()

    if len(candidates) == 1:
        return candidates[0][1]

    scored = []
    for lang_code, text in candidates:
        score = len(text.split())
        lower = text.lower()
        if lang_code == "hi-IN" and should_force_hindi(lower):
            score += 2
        if lang_code == "en-IN" and any(w in lower for w in ["what", "time", "who", "how", "why"]):
            score += 2
        scored.append((score, text))

    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[0][1]

# ─────────────────────────────────────────────
# Time query
# ─────────────────────────────────────────────
def detect_time_query(text_lower):
    if any(p in text_lower for p in TIME_PHRASES_HI):
        return True
    if any(p in text_lower for p in TIME_PHRASES_EN):
        return True
    words = set(text_lower.split())
    query_markers = {"what","kya","tell","check","know","give","bata","abhi","current","now"}
    if bool(words & TIME_TOKENS_HI) and words & query_markers:
        return True
    if bool(words & TIME_TOKENS_EN) and words & query_markers:
        return True
    return False

def get_time_reply(lang):
    now = datetime.now()
    hour12 = now.strftime("%I").lstrip("0") or "12"
    minute = now.strftime("%M")
    if lang == "hi":
        if minute == "00":
            return f"Boss, abhi {hour12} baje hain."
        return f"Boss, abhi {hour12} bajkar {minute} minute hue hain."
    return f"Boss, it is {now.strftime('%I:%M %p').lstrip('0')}."

# ─────────────────────────────────────────────
# Math engine
# ─────────────────────────────────────────────
ALLOWED_BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
ALLOWED_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}

def safe_calculate(text):
    expr = (text.lower()
    .replace("plus", "+").replace("minus", "-")
    .replace("into", "*").replace("multiplied by", "*")
    .replace("multiply by", "*").replace("divide by", "/"))
    tree = ast.parse(expr, mode="eval")

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, (ast.Constant, ast.Num)):
            v = node.value if hasattr(node, "value") else node.n
            if isinstance(v, (int, float)):
                return v
        if isinstance(node, ast.BinOp) and type(node.op) in ALLOWED_BIN_OPS:
            return ALLOWED_BIN_OPS[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in ALLOWED_UNARY_OPS:
            return ALLOWED_UNARY_OPS[type(node.op)](_eval(node.operand))
        raise ValueError("Unsupported expression")
    return _eval(tree)

def is_math_query(text_lower):
    math_words = ["plus", "minus", "into", "multiply", "divide"]
    return (any(op in text_lower for op in ["+", "-", "*", "/"])
            or any(w in text_lower for w in math_words))

# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────
def is_sensitive_action(text_lower):
    return any(w in text_lower for w in SENSITIVE_TOOL_WORDS)

def wants_memory(text_lower):
    return any(w in text_lower for w in MEMORY_HINTS)

def should_continue_topic(text_lower):
    return text_lower in ["more", "tell more", "continue"]

# ─────────────────────────────────────────────
# Startup
# ─────────────────────────────────────────────
if not is_enrolled():
    speak("Hello Boss. Before we begin, I need to learn your voice.", "en")
    enroll_boss()

print("Hello Boss. Voice Sweety is ready. Say 'exit' to stop.\n")
start_screen_watcher()

# ─────────────────────────────────────────────
# Main loop
# ─────────────────────────────────────────────
print("Entering main loop...")
time.sleep(1)

while True:
    try:
        print("Loop started")
        print("Opening microphone")

        try:
            # FIXED: Use default microphone, no hardcoded device_index
            with sr.Microphone() as source:
                print("Microphone opened")
                print("Speak now...")
                # FIXED: Longer ambient noise adjustment
                recognizer.adjust_for_ambient_noise(source, duration=1.0)
                # FIXED: Longer phrase time limit
                audio = recognizer.listen(
                    source,
                    timeout=None,
                    phrase_time_limit=8
                )
                print("Audio captured")
        except Exception as e:
            print("MIC ERROR:", e)
            time.sleep(1)
            continue

        user_text = transcribe_audio(audio)
        print("Transcribed:", user_text)
        print("RAW:", repr(user_text))

        if not user_text.strip():
            continue

        text_lower = normalize_text(user_text)

        # Duplicate protection
        now = time.time()
        if text_lower == last_command and now - last_command_time < 3:
            print("Duplicate ignored")
            continue

        last_command = text_lower
        last_command_time = now

        print(f"\nBoss: {user_text}")
        print("Detecting language")
        lang = detect_language(user_text)
        print("Language detected:", lang)
        print(f"LANG: {lang}")
        dangerous = [
            "shutdown",
            "restart",
            "sleep"
        ]

        if any(x in text_lower for x in dangerous):

            pending_command = user_text

            waiting_confirmation = True

            speak(
                "Boss confirm. Say yes or no.",
                "en"
            )

        else:

            tool_res = handle_tool(user_text)

            if tool_res:
                speak(tool_res, lang)

        # ── Sleep ────────────────────────────
        if any(cmd in text_lower for cmd in SLEEP_WORDS):
            awake = False
            speak("Sleeping Boss.", "en")
            continue

        # ── Wake ─────────────────────────────
        if not awake:
            if any(w in text_lower for w in WAKE_WORDS):
                awake = True
                # FIXED: Wake confirmation beeps
                winsound.Beep(800, 150)
                winsound.Beep(1000, 150)
                speak("Yes Boss?", "en")
                continue
            else:
                continue

        # ── Stop speaking ────────────────────
        if any(x in text_lower for x in STOP_WORDS):
            stop_speaking()
            speak("Stopped Boss.", "en")
            continue

        # ── Exit ─────────────────────────────
        if text_lower == "exit":
            speak("Goodbye Boss.", "en")
            break

        # ── Quick replies ────────────────────
        if text_lower in QUICK_REPLIES:
            reply, reply_lang = QUICK_REPLIES[text_lower]
            speak(reply, reply_lang)
            continue

        # ── Time ─────────────────────────────
        if detect_time_query(text_lower):
            reply = get_time_reply(lang)
            print(f"\nSweety: {reply}")
            speak(reply, lang)
            continue

        # ── Task control ─────────────────────
        if text_lower == "continue":
            speak("Continuing Boss." if current_task else "No active task.", "en")
            if current_task:
                handle_tool(current_task["text"])
            continue

        if text_lower == "pause":
            if current_task:
                paused_task = current_task
                current_task = {}
                speak("Task paused Boss.", "en")
            else:
                speak("No active task.", "en")
            continue

        if text_lower == "resume":
            if paused_task:
                current_task = paused_task
                paused_task = None
                speak("Resuming Boss.", "en")
                handle_tool(current_task["text"])
            else:
                speak("No paused task.", "en")
            continue

        if text_lower == "cancel":
            current_task = {}
            paused_task = None
            last_plan = []
            speak("Task cancelled Boss.", "en")
            continue

        # ── Confirmation pending ──────────────
        if pending_command:
            YES_WORDS = ["yes", "yes boss", "continue", "confirm", "do it"]
            NO_WORDS = ["no", "cancel", "stop"]

            if text_lower in YES_WORDS:
                cmd = pending_command
                pending_command = None
                tool_res = handle_tool(cmd)
                if tool_res:
                    speak(tool_res, lang)
                continue

            elif text_lower in NO_WORDS:
                pending_command = None
                speak("Cancelled Boss.", "en")
                continue

        # ── Access control ───────────────────
        wav_bytes = audio.get_wav_data()
        caller_is_boss = is_boss(wav_bytes, lang)
        handled = False

        # ═════════════════════════════════════════════════════════════════
        # SMART MEMORY SECTION
        # ═════════════════════════════════════════════════════════════════

        # ── Smart Memory (conversations, reminders, facts) ──
        if not handled and wants_smart_memory(text_lower):
            response = handle_smart_memory(user_text, lang)
            if response:
                speak(response, lang)
                handled = True

        # ── Reminders ──
        if not handled and wants_reminder(text_lower):
            reminder_text = text_lower.replace('remind me to', '').replace('remind me', '').replace('set a reminder', '').strip()
            if reminder_text:
                add_reminder(reminder_text)
                speak("Got it Boss, I will remind you to " + reminder_text + ".", lang)
                handled = True

        # ── Learn Facts ──
        if not handled and wants_learn(text_lower):
            learn_text = text_lower.replace('learn this', '').replace('remember this fact', '').replace('sweety learn', '').replace('sweety remember that', '').strip()
            if ' is ' in learn_text:
                parts = learn_text.split(' is ', 1)
                topic = parts[0].strip()
                fact = parts[1].strip()
                learn_fact(topic, fact)
                speak("Got it Boss, I learned that " + topic + " is " + fact + ".", lang)
                handled = True

        # ═════════════════════════════════════════════════════════════════

        # ── Memory ───────────────────────────
        if not handled and wants_memory(text_lower):
            if caller_is_boss:
                reply = handle_memory(user_text)
                if reply:
                    speak(reply, lang)
                    handled = True
            else:
                speak("Only Boss can use memory commands.", "en")
                handled = True

        # ── Screen ───────────────────────────
        if not handled:
            screen_reply = handle_screen(user_text)
            if screen_reply:
                if caller_is_boss:
                    speak(screen_reply, lang)
                else:
                    speak("Only Boss can use screen control.", "en")
                handled = True

        # ── Search ───────────────────────────
        if not handled and is_search_query(user_text):
            speak("Searching Boss.", lang)
            search_reply = handle_search(user_text, lang)
            if search_reply:
                print(f"\nSweety (Search): {search_reply}\n")
                speak(search_reply, lang)
            handled = True

        # ── Tools ────────────────────────────
        if not handled and is_sensitive_action(text_lower):
            if caller_is_boss:
                tool_res = handle_tool(user_text)
                if tool_res:
                    print("\nTOOL:", tool_res)
                    speak(tool_res, lang)
                    handled = True
            else:
                speak("Only Boss can execute commands.", "en")
                handled = True

        # ── Math ─────────────────────────────
        if not handled and is_math_query(text_lower):
            try:
                result = safe_calculate(text_lower)
                if isinstance(result, float) and result.is_integer():
                    result = int(result)
                print(f"\nSweety: {result}")
                speak(str(result), lang)
                handled = True
            except Exception as e:
                print(f"Math error: {e}")

        # ── AI chat ──────────────────────────
        if not handled:
            if len(user_text.split()) > 3:
                last_topic = user_text

            content = (
                f"Continue topic: {last_topic}"
                if should_continue_topic(text_lower)
                else user_text
            )

            conversation_history.append({"role": "user", "content": content})
            conversation_history = conversation_history[-6:]

            if lang == "hi":
                lang_rule = "CRITICAL: Reply ONLY in Hindi. Every word must be Hindi. Technical terms like Python, YouTube, Google can stay in English."
            else:
                lang_rule = "CRITICAL: Reply ONLY in English. Every word must be English. No other language whatsoever."

            system_prompt = (
                build_system_prompt()
                + f"\n{lang_rule}"
                + f"\nCurrent topic: {last_topic}"
            )

            winsound.Beep(900, 120)
            print(f"\nAI CHAT | lang={lang} | input={user_text}")

            try:
                reply = ask_fast([
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"[{lang.upper()}] {user_text}"},
                ])

                conversation_history.append({"role": "assistant", "content": reply})
                print(f"\nSweety: {reply}\n")
                speak(reply, lang)
                
                # ── Save to Smart Memory ──
                save_interaction(user_text, reply, last_topic)
                
            except Exception as e:
                print(f"AI CHAT ERROR: {e}")
                speak("Sorry Boss, I'm having trouble right now.", "en")

    except sr.UnknownValueError:
        print("Silence or noise detected — ignoring.")
        continue

    except KeyboardInterrupt:
        print("Stopped.")
        break

    except Exception as e:
        if "listening timed out" in str(e).lower():
            print("Waiting for Boss...")
            continue
        import traceback
        print("\nERROR:")
        traceback.print_exc()