# ─────────────────────────────────────────────────────────────────────────────
# screen.py
# Handles screen capture and analysis for Sweety.
# Sweety watches the screen continuously in the background.
# She only describes or acts on it when Boss asks.
# ─────────────────────────────────────────────────────────────────────────────

import os
import json
import base64
import threading
import time

import mss
import mss.tools
from PIL import Image
from ollama import chat
from brain import ask_fast  # add to imports

# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────
SCREENSHOT_DIR    = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
LATEST_SCREENSHOT = os.path.join(SCREENSHOT_DIR, "latest.png")
CAPTURE_INTERVAL  = 5
MAX_IMAGE_WIDTH   = 1280

os.makedirs(SCREENSHOT_DIR, exist_ok=True)

_latest_screenshot_path = None
_screen_lock = threading.Lock()


# ─────────────────────────────────────────────
# Capture screenshot
# ─────────────────────────────────────────────
def capture_screen():
    global _latest_screenshot_path
    try:
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            raw     = sct.grab(monitor)
            img     = Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")

            if img.width > MAX_IMAGE_WIDTH:
                ratio  = MAX_IMAGE_WIDTH / img.width
                height = int(img.height * ratio)
                img    = img.resize((MAX_IMAGE_WIDTH, height), Image.LANCZOS)

            img.save(LATEST_SCREENSHOT, "PNG")

            with _screen_lock:
                _latest_screenshot_path = LATEST_SCREENSHOT

            return LATEST_SCREENSHOT

    except Exception as e:
        print(f"Screen capture error: {repr(e)}")
        return None


# ─────────────────────────────────────────────
# Background watcher
# ─────────────────────────────────────────────
_watcher_running = False
_watcher_thread  = None


def _watcher_loop():
    while _watcher_running:
        capture_screen()
        time.sleep(CAPTURE_INTERVAL)


def start_screen_watcher():
    global _watcher_running, _watcher_thread
    if _watcher_running:
        return
    _watcher_running = True
    _watcher_thread  = threading.Thread(target=_watcher_loop, daemon=True)
    _watcher_thread.start()
    print("Screen watcher started.")


def stop_screen_watcher():
    global _watcher_running
    _watcher_running = False


# ─────────────────────────────────────────────
# Image to base64
# ─────────────────────────────────────────────
def image_to_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


# ─────────────────────────────────────────────
# Analyze screen with llava
# ─────────────────────────────────────────────
def analyze_screen(question="What do you see on the screen?"):
    path = capture_screen()
    if not path:
        return "Sorry Boss, I couldn't capture the screen right now."

    try:
        response = chat(
    model="llava",
    messages=[
        {
            "role": "user",
            "content": (
                f"You are Sweety, a voice assistant. "
                f"Look at this screenshot and answer in ONE short sentence only: {question}\n"
                f"Maximum 15 words. No bullet points, no markdown, no symbols."
            ),
            "images": [image_to_base64(path)],
        }
    ],
)
        return response["message"]["content"]

    except Exception as e:
        print(f"Screen analysis error: {repr(e)}")
        return "Boss, I had trouble analyzing the screen."





def is_screen_question(user_text):
    text = user_text.lower()

    keywords = [
        "what do you see",
        "what's on my screen",
        "screen",
        "read this",
        "what am i looking at",
        "describe my screen",
        "help me with this",
    ]

    return any(k in text for k in keywords)

# ─────────────────────────────────────────────
# Main handler
# ─────────────────────────────────────────────
def handle_screen(user_text):
    if not is_screen_question(user_text):
        return None
    return analyze_screen(question=user_text)