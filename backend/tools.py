import os
import json
import subprocess
import webbrowser
from brain import ask_fast
import pyautogui
import time
from executor import open_target
from safety import confirm_action

LAST_OPENED = None

TOOL_PROMPT = """You are a tool router for an AI assistant called Sweety running on Windows 11.

Given a voice command from Boss, decide if it maps to a tool action.

Respond ONLY with valid JSON. No explanation, no markdown.

If a tool matches:
{"action": "open_chrome"}
{"action": "open_youtube"}
{"action": "open_vscode"}
{"action": "open_folder"}
{"action": "run_python", "file": "test.py"}
{"action": "shutdown"}
{"action": "restart"}
{"action": "sleep"}
{"action": "close", "target": "notepad"}

If no tool matches:
{"action": "none"}

Available tools and when to use them:
- open_chrome: open browser, Google, Chrome (chrome kholo, open browser)
- open_youtube: open YouTube (youtube kholo, youtube chala)
- open_vscode: open VS Code, coding (vs code kholo, coding karna hai)
- open_folder: open Desktop or folder (folder kholo, desktop dikhao)
- run_python: run a Python script (run python, script chalao)
- shutdown: shut down the PC (PC band karo, shutdown karo)
- restart: restart the PC (restart karo, PC restart)
- sleep: put PC to sleep (PC sula do, sleep mode)
- close: close or kill a program like chrome, notepad, calculator (close notepad, chrome band karo)

Be generous — match intent, not exact words. Support Hindi and English."""


def detect_tool_intent(user_text):
    print("TOOL CHECK")

    text = user_text.lower().strip()
    ALIASES = {

"calc":"calculator",
"calculator kholo":"open calculator",
"calc kholo":"open calculator",
"open calc":"open calculator",

"chrome kholo":"open chrome",
"browser kholo":"open chrome",

"youtube chalao":"open youtube",
"youtube kholo":"open youtube",

"vs code kholo":"open vscode",

"pc band karo":"shutdown",
"band karo pc":"shutdown",

"restart pc":"restart",
"restart karo":"restart",

"sleep mode":"sleep"
}

    text = ALIASES.get(
    text,
    text
)

    # UNIVERSAL CLOSE
    if text.startswith("close "):
        target = text.replace("close", "", 1).strip()
        return {
            "action": "close",
            "target": target
        }
    elif text.endswith(" band karo") or text.endswith(" band krdo"):
        target = text.replace("band karo", "").replace("band krdo", "").strip()
        return {
            "action": "close",
            "target": target
        }

    # UNIVERSAL OPEN
    if text.startswith("open "):
        target = text.replace("open", "", 1).strip()
        return {
            "action": "open",
            "target": target
        }

    # SEARCH ON YOUTUBE
    if "youtube search" in text:
        query = text.replace("youtube search", "").strip()
        return {
            "action": "open_youtube",
            "query": query
        }

    # OPEN YOUTUBE
    if "youtube" in text:
        return {
            "action": "open_youtube"
        }

    # FALLBACK TO AI
    try:
        raw = ask_fast([
            {
                "role": "system",
                "content": TOOL_PROMPT
            },
            {
                "role": "user",
                "content": text
            }
        ])

        return json.loads(raw)

    except:
        return {
            "action": "none"
        }


# ─────────────────────────────────────────────
# Tool functions
# ─────────────────────────────────────────────

def open_chrome():
    global LAST_OPENED

    LAST_OPENED = "chrome"

    webbrowser.open(
        "https://www.google.com"
    )

    return "Opening Chrome, Boss."


def open_youtube(query=None):
    global LAST_OPENED
    LAST_OPENED = "youtube"
    if query:
        url = (
            "https://www.youtube.com/results?search_query="
            + query.replace(" ", "+")
        )
    else:
        url = "https://www.youtube.com"

    webbrowser.open(url)

    return (
        f"Opening YouTube and searching {query}, Boss."
        if query
        else "Opening YouTube, Boss."
    )


def open_first_video():
    time.sleep(1)
    pyautogui.press("tab")
    time.sleep(0.3)
    pyautogui.press("tab")
    time.sleep(0.3)
    pyautogui.press("enter")
    return "Opening first video, Boss."


def open_vs_code():
    global LAST_OPENED
    LAST_OPENED = "vscode"
    try:
        subprocess.Popen("code")
        return "Opening VS Code, Boss."
    except:
        return "VS Code not found in PATH, Boss."


def open_folder():
    global LAST_OPENED
    LAST_OPENED = "desktop"
    path = os.path.expanduser("~/Desktop")
    os.startfile(path)
    return "Opening Desktop folder, Boss."


def run_python_file(file_path="test.py"):
    try:
        result = subprocess.run(
            ["python", file_path],
            capture_output=True,
            text=True
        )
        return result.stdout if result.stdout else "Script executed, Boss."
    except Exception as e:
        return f"Error running script, Boss: {str(e)}"


def close_target(intent):
    target = intent.get("target")
    if not target:
        return "No target specified to close, Boss."

    PROCESS_MAP = {
        "calculator": "CalculatorApp.exe",
        "notepad": "notepad.exe",
        "chrome": "chrome.exe",
        "edge": "msedge.exe",
        "youtube": "chrome.exe",
        "spotify": "Spotify.exe",
        "explorer": "explorer.exe",
        "cmd": "cmd.exe",
    }

    exe = PROCESS_MAP.get(target, f"{target}.exe")
    os.system(f'taskkill /f /im "{exe}"')
    return f"Closing {target}, Boss."


def shutdown_pc():
    subprocess.run(["shutdown", "/s", "/t", "5"])
    return "Shutting down in 5 seconds, Boss. Goodbye."


def restart_pc():
    subprocess.run(["shutdown", "/r", "/t", "5"])
    return "Restarting in 5 seconds, Boss."


def sleep_pc():
    subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
    return "Going to sleep, Boss. Goodnight."


# ─────────────────────────────────────────────
# Tool map — action name → function
# ─────────────────────────────────────────────

dangerous = [
    "shutdown",
    "restart",
    "sleep",
    "delete",
    "close"
]

TOOL_MAP = {
    "open_chrome": lambda _: open_chrome(),
    "open_youtube": lambda intent: open_youtube(
        intent.get("query", None)
        if isinstance(intent, dict)
        else None
    ),
    "open_first_video": lambda intent: open_first_video(),
    "open": lambda intent: open_target(intent.get("target")),
    "open_vscode": lambda _: open_vs_code(),
    "open_folder": lambda _: open_folder(),
    "run_python": lambda intent: run_python_file(intent.get("file", "test.py")),
    "close": lambda intent: close_target(intent),
    "shutdown": lambda _: shutdown_pc(),
    "restart": lambda _: restart_pc(),
    "sleep": lambda _: sleep_pc(),
}

ACTION_DESCRIPTIONS = {
    "shutdown": "shut down the PC",
    "restart": "restart the PC",
    "sleep": "put the PC to sleep",
}


# ─────────────────────────────────────────────
# Main handler — called from voice_sweety.py
# ─────────────────────────────────────────────

def handle_tool(user_text):
    global LAST_OPENED

    if user_text.lower() in [
        "open again",
        "reopen",
        "open previous"
    ]:
        if LAST_OPENED:
            intent = {
                "action": "open",
                "target": LAST_OPENED
            }
        else:
            return "Nothing opened before."
    else:
        intent = detect_tool_intent(user_text)

    print("\nINTENT:", intent)

    if not isinstance(intent, dict):
        return None

    action = intent.get("action", "none")

    if action == "none":
        return None

    handler = TOOL_MAP.get(action)

    if not handler:
      return None

# Confirmation handled inside voice_sweety.py

    if action == "open":
      LAST_OPENED = intent.get("target")

    return handler(intent)