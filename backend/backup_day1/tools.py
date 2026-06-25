import os
import json
import subprocess
import webbrowser
from brain import ask_fast


from safety import confirm_action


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

If no tool matches:
{"action": "none"}

Available tools and when to use them:
- open_chrome:  open browser, Google, Chrome (chrome kholo, open browser)
- open_youtube: open YouTube (youtube kholo, youtube chala)
- open_vscode:  open VS Code, coding (vs code kholo, coding karna hai)
- open_folder:  open Desktop or folder (folder kholo, desktop dikhao)
- run_python:   run a Python script (run python, script chalao)
- shutdown:     shut down the PC (PC band karo, shutdown karo)
- restart:      restart the PC (restart karo, PC restart)
- sleep:        put PC to sleep (PC sula do, sleep mode)

Be generous — match intent, not exact words. Support Hindi and English."""


def detect_tool_intent(user_text):

    print("TOOL CHECK")

    text = user_text.lower()

    # YOUTUBE

    if "youtube" in text:

        query = None

        if "search" in text:

            query = (
                text
                .split(
                    "search",
                    1
                )[-1]
                .strip()
            )

        return {
            "action": "open_youtube",
            "query": query
        }

    # CHROME

    if (
        "chrome" in text
        or
        "browser" in text
        or
        "google" in text
    ):

        return {
            "action": "open_chrome"
        }

    # FALLBACK

    try:

        raw = ask_fast([

            {
                "role": "system",
                "content": TOOL_PROMPT
            },

            {
                "role": "user",
                "content": user_text
            }

        ])

        return json.loads(
            raw.strip()
        )

    except:

        return {
            "action": "none"
        }
# ─────────────────────────────────────────────
# Tool functions
# ─────────────────────────────────────────────

def open_chrome():
    webbrowser.open("https://www.google.com")
    return "Opening Chrome, Boss."
def open_youtube(query=None):

    if query:

        url = (
            "https://www.youtube.com/results?search_query="
            +
            query
            .replace(
                " ",
                "+"
            )
        )

    else:

        url = (
            "https://www.youtube.com"
        )

    webbrowser.open(
        url
    )

    return (
        f"Opening YouTube and searching {query}, Boss."
        if query
        else
        "Opening YouTube, Boss."
    )
    

def open_vs_code():
    try:
        subprocess.Popen("code")
        return "Opening VS Code, Boss."
    except:
        return "VS Code not found in PATH, Boss."

def open_folder():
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

def shutdown_pc():
    # Confirmation happens before this is called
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

# Actions that need voice confirmation before running
DANGEROUS = {"shutdown", "restart", "sleep"}

TOOL_MAP = {
    "open_chrome":  lambda _: open_chrome(),
    "open_youtube":lambda intent:open_youtube(intent.get("query")),
    "open_vscode":  lambda _: open_vs_code(),
    "open_folder":  lambda _: open_folder(),
    "run_python":   lambda intent: run_python_file(intent.get("file", "test.py")),
    "shutdown":     lambda _: shutdown_pc(),
    "restart":      lambda _: restart_pc(),
    "sleep":        lambda _: sleep_pc(),
}

# Human-readable descriptions for confirmation prompts
ACTION_DESCRIPTIONS = {
    "shutdown": "shut down the PC",
    "restart":  "restart the PC",
    "sleep":    "put the PC to sleep",
}


# ─────────────────────────────────────────────
# Main handler — called from voice_sweety.py
# ─────────────────────────────────────────────

def handle_tool(user_text):
    intent = detect_tool_intent(user_text)
    action = intent.get("action", "none")

    if action == "none":
        return None

    handler = TOOL_MAP.get(action)
    if not handler:
        return None

    # If dangerous — ask Boss for confirmation before doing anything
    if action in DANGEROUS:
        description = ACTION_DESCRIPTIONS.get(action, action)
        confirmed = confirm_action(description)
        if not confirmed:
            return None  # Cancelled — say nothing, voice_sweety already handled it

    return handler(intent)