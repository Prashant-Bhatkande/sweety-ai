# SWEETY FIX SCRIPT - Run this in PowerShell
# This replaces the broken files with fixed versions

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  SWEETY FIX - Replacing broken files" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

cd C:\Users\VICTUS\Desktop\Sweety\backend

# Backup current files first
$backupDir = "..\backup_fix_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
New-Item -ItemType Directory -Path $backupDir -Force | Out-Null
Copy-Item -Path "brain.py", "tools.py", "memory_engine.py", "screen.py" -Destination $backupDir -Force -ErrorAction SilentlyContinue
Write-Host "Backup created at: $backupDir" -ForegroundColor Green
Write-Host ""

# Fix 1: brain.py - dict access bug
Write-Host "Fixing brain.py..." -ForegroundColor Yellow
$brain = @"
from ollama import chat

FAST_MODEL = "phi4-mini"
SMART_MODEL = "qwen3:8b"

def ask_fast(messages):
    print("FAST MODEL CALLED")
    try:
        response = chat(
            model=FAST_MODEL,
            messages=messages,
            options={
                "temperature": 0.15,
                "num_predict": 30,
                "top_k": 30,
                "top_p": 0.85,
                "repeat_penalty": 1.2,
                "stop": [
                    "\n\n",
                    "Boss:",
                    "User:",
                    "Assistant:"
                ]
            }
        )
        text = response.message.content.strip()
        if "." in text:
            text = text.split(".")[0] + "."
        print("RAW REPLY:", repr(text))
        return text
    except Exception as e:
        print(f"FAST MODEL ERROR: {e}")
        return "Sorry Boss, I'm having trouble thinking."

def ask_smart(messages):
    print("SMART MODEL CALLED")
    try:
        response = chat(
            model=SMART_MODEL,
            messages=messages,
        )
        reply = response.message.content
        if "" in reply:
            reply = reply.split("")[-1].strip()
        return reply
    except Exception as e:
        print(f"SMART MODEL ERROR: {e}")
        return "Sorry Boss, I'm having trouble thinking."

def ask_brain(messages):
    return ask_smart(messages)
"@
Set-Content -Path "brain.py" -Value $brain -Force
Write-Host "  brain.py fixed" -ForegroundColor Green

# Fix 2: tools.py - keyword-based intent (no AI)
Write-Host "Fixing tools.py..." -ForegroundColor Yellow
$tools = @"
import os
import subprocess
import webbrowser
import pyautogui
import time

LAST_OPENED = None

WEB = {
    "youtube": "https://youtube.com",
    "chrome": "https://google.com",
    "google": "https://google.com",
    "gmail": "https://mail.google.com",
    "chatgpt": "https://chat.openai.com",
    "claude": "https://claude.ai",
    "netflix": "https://netflix.com",
    "spotify": "https://open.spotify.com",
    "instagram": "https://instagram.com",
    "twitter": "https://twitter.com",
    "x": "https://x.com",
    "facebook": "https://facebook.com",
    "whatsapp web": "https://web.whatsapp.com",
    "github": "https://github.com",
    "stackoverflow": "https://stackoverflow.com",
    "reddit": "https://reddit.com",
    "amazon": "https://amazon.in",
    "flipkart": "https://flipkart.com",
    "swiggy": "https://swiggy.com",
    "zomato": "https://zomato.com",
    "maps": "https://maps.google.com",
    "google maps": "https://maps.google.com",
    "drive": "https://drive.google.com",
    "google drive": "https://drive.google.com",
    "docs": "https://docs.google.com",
    "sheets": "https://sheets.google.com",
    "translate": "https://translate.google.com",
    "news": "https://news.google.com",
    "weather": "https://weather.com",
    "paytm": "https://paytm.com",
    "phonepe": "https://phonepe.com",
}

APPS = {
    "calculator": "calc",
    "notepad": "notepad",
    "paint": "mspaint",
    "cmd": "cmd",
    "terminal": "wt",
    "powershell": "powershell",
    "explorer": "explorer",
    "file manager": "explorer",
    "files": "explorer",
    "this pc": "explorer ::{20D04FE0-3AEA-1069-A2D8-08002B30309D}",
    "my computer": "explorer ::{20D04FE0-3AEA-1069-A2D8-08002B30309D}",
    "my pc": "explorer ::{20D04FE0-3AEA-1069-A2D8-08002B30309D}",
    "desktop": "explorer ::{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}",
    "downloads": "explorer ::{374DE290-123F-4565-9164-39C4925E467B}",
    "documents": "explorer ::{A8CDFF1C-4878-43be-B5FD-F8091C1C60D0}",
    "pictures": "explorer ::{3ADD1653-EB32-4cb0-BBD7-DFA0ABB5ACCA}",
    "music": "explorer ::{1CF1260C-4DD0-4ebb-811F-33C572699FDE}",
    "videos": "explorer ::{A0953C92-50DC-43bf-BE83-3742FED03C9C}",
    "task manager": "taskmgr",
    "control panel": "control",
    "settings": "ms-settings:",
    "camera": "microsoft.windows.camera:",
    "photos": "ms-photos:",
    "clock": "ms-clock:",
    "calendar": "outlookcal:",
    "mail": "outlookmail:",
    "store": "ms-windows-store:",
    "vs code": "code",
    "vscode": "code",
    "visual studio code": "code",
    "vlc": "vlc",
    "spotify": "spotify",
    "discord": "discord",
    "steam": "steam",
    "obs": "obs64",
    "blender": "blender",
    "whatsapp": "shell:AppsFolder\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App",
    "telegram": "shell:AppsFolder\TelegramMessengerLLP.TelegramDesktop_t4vj0pshhgkwm!Telegram",
    "excel": "excel",
    "word": "winword",
    "powerpoint": "powerpnt",
    "outlook": "outlook",
    "chrome": "chrome",
    "firefox": "firefox",
    "edge": "msedge",
    "recycle bin": "explorer ::{645FF040-5081-101B-9F08-00AA002F954E}",
    "network": "explorer ::{F02C1A0D-BE21-4350-88B0-7367FC96EF3C}",
}

def open_chrome():
    global LAST_OPENED
    LAST_OPENED = "chrome"
    webbrowser.open("https://www.google.com")
    return "Opening Chrome, Boss."

def open_youtube(query=None):
    global LAST_OPENED
    LAST_OPENED = "youtube"
    if query:
        url = "https://www.youtube.com/results?search_query=" + query.replace(" ", "+")
    else:
        url = "https://www.youtube.com"
    webbrowser.open(url)
    return f"Opening YouTube and searching {query}, Boss." if query else "Opening YouTube, Boss."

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
        result = subprocess.run(["python", file_path], capture_output=True, text=True)
        return result.stdout if result.stdout else "Script executed, Boss."
    except Exception as e:
        return f"Error running script, Boss: {str(e)}"

def close_target(intent):
    target = intent.get("target") if isinstance(intent, dict) else intent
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

def open_target(target):
    if not target:
        return "What should I open Boss?"
    target_clean = target.lower().strip()
    if target_clean in WEB:
        webbrowser.open(WEB[target_clean])
        return f"Opening {target} Boss."
    if target_clean in APPS:
        cmd = APPS[target_clean]
        try:
            if (cmd.startswith("shell:") or cmd.startswith("ms-") or cmd.startswith("microsoft.") or cmd.startswith("explorer") or cmd.startswith("outlook")):
                subprocess.Popen(cmd, shell=True)
            else:
                subprocess.Popen(cmd)
            return f"Opening {target} Boss."
        except Exception as e:
            print(f"APPS launch error: {e}")
    try:
        subprocess.Popen(target_clean)
        return f"Opening {target} Boss."
    except:
        pass
    return f"Could not find {target} Boss."

def detect_tool_intent(user_text):
    print("TOOL CHECK (keyword)")
    text = user_text.lower().strip()
    ALIASES = {
        "calc": "calculator",
        "calculator kholo": "open calculator",
        "calc kholo": "open calculator",
        "open calc": "open calculator",
        "chrome kholo": "open chrome",
        "browser kholo": "open chrome",
        "google kholo": "open chrome",
        "youtube chalao": "open youtube",
        "youtube kholo": "open youtube",
        "vs code kholo": "open vscode",
        "pc band karo": "shutdown",
        "band karo pc": "shutdown",
        "computer band karo": "shutdown",
        "restart karo": "restart",
        "restart pc": "restart",
        "pc sula do": "sleep",
        "sleep mode": "sleep",
        "so jao": "sleep",
    }
    text = ALIASES.get(text, text)
    if text.startswith("close "):
        target = text.replace("close", "", 1).strip()
        return {"action": "close", "target": target}
    elif text.endswith(" band karo") or text.endswith(" band krdo"):
        target = text.replace("band karo", "").replace("band krdo", "").strip()
        return {"action": "close", "target": target}
    if text.startswith("open "):
        target = text.replace("open", "", 1).strip()
        return {"action": "open", "target": target}
    if "youtube search" in text:
        query = text.replace("youtube search", "").strip()
        return {"action": "open_youtube", "query": query}
    if "chrome" in text or "browser" in text or "google" in text:
        return {"action": "open_chrome"}
    if "youtube" in text:
        return {"action": "open_youtube"}
    if "vs code" in text or "vscode" in text or "coding" in text:
        return {"action": "open_vscode"}
    if "folder" in text or "desktop" in text or "files" in text:
        return {"action": "open_folder"}
    if "shutdown" in text or "pc band" in text:
        return {"action": "shutdown"}
    if "restart" in text:
        return {"action": "restart"}
    if "sleep" in text or "so jao" in text or "sula do" in text:
        return {"action": "sleep"}
    if text.startswith("run python") or text.startswith("script chalao") or text.startswith("python chalao"):
        file = "test.py"
        words = text.split()
        for w in words:
            if w.endswith(".py"):
                file = w
                break
        return {"action": "run_python", "file": file}
    return {"action": "none"}

dangerous = ["shutdown", "restart", "sleep", "delete", "close"]

TOOL_MAP = {
    "open_chrome": lambda _: open_chrome(),
    "open_youtube": lambda intent: open_youtube(intent.get("query") if isinstance(intent, dict) else None),
    "open_first_video": lambda _: open_first_video(),
    "open": lambda intent: open_target(intent.get("target") if isinstance(intent, dict) else intent),
    "open_vscode": lambda _: open_vs_code(),
    "open_folder": lambda _: open_folder(),
    "run_python": lambda intent: run_python_file(intent.get("file", "test.py") if isinstance(intent, dict) else "test.py"),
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

def handle_tool(user_text):
    global LAST_OPENED
    if user_text.lower() in ["open again", "reopen", "open previous"]:
        if LAST_OPENED:
            intent = {"action": "open", "target": LAST_OPENED}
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
    if action == "open":
        LAST_OPENED = intent.get("target")
    return handler(intent)
"@
Set-Content -Path "tools.py" -Value $tools -Force
Write-Host "  tools.py fixed (keyword-based, no AI)" -ForegroundColor Green

# Fix 3: memory_engine.py - keyword-based (no AI)
Write-Host "Fixing memory_engine.py..." -ForegroundColor Yellow
$mem = @"
from memory import get_preference, set_preference, load_memory

def detect_memory_intent(user_text):
    print("MEMORY CHECK (keyword)")
    text = user_text.lower().strip()
    save_patterns = ["remember", "yaad rakho", "mera", "my name is", "my favorite", "i like", "i love", "i prefer", "main", "mujhe pasand"]
    recall_patterns = ["who am i", "what is my", "mera naam", "mera favorite", "what do you know", "what do you remember", "kya yaad hai", "kya hai mera", "batao mera"]
    recall_all_patterns = ["what do you know about me", "what do you remember about me", "tell me everything", "sab batao", "sab kuch batao", "what have you saved", "kya kya yaad hai"]

    if any(p in text for p in save_patterns):
        if "name is" in text or "naam" in text:
            return {"action": "save", "key": "name", "value": text.replace("my name is", "").replace("mera naam", "").strip()}
        if "favorite color" in text or "pasand ka rang" in text:
            return {"action": "save", "key": "favorite_color", "value": text.replace("my favorite color is", "").replace("mera pasand ka rang", "").strip()}
        if "favorite food" in text or "pasand ka khana" in text:
            return {"action": "save", "key": "favorite_food", "value": text.replace("my favorite food is", "").replace("mera pasand ka khana", "").strip()}
        if "favorite game" in text or "pasand ka game" in text:
            return {"action": "save", "key": "favorite_game", "value": text.replace("my favorite game is", "").replace("mera pasand ka game", "").strip()}
        words = text.split()
        if "is" in words:
            idx = words.index("is")
            key = " ".join(words[:idx]).replace("my", "").replace("remember", "").replace("that", "").strip()
            value = " ".join(words[idx+1:]).strip()
            if key and value:
                return {"action": "save", "key": key.replace(" ", "_"), "value": value}
        return {"action": "save", "key": "note", "value": text}

    if any(p in text for p in recall_all_patterns):
        return {"action": "recall_all"}

    if any(p in text for p in recall_patterns):
        if "name" in text or "naam" in text:
            return {"action": "recall", "key": "name"}
        if "color" in text or "rang" in text:
            return {"action": "recall", "key": "favorite_color"}
        if "food" in text or "khana" in text:
            return {"action": "recall", "key": "favorite_food"}
        if "game" in text:
            return {"action": "recall", "key": "favorite_game"}
        return {"action": "recall", "key": "name"}

    return {"action": "none"}

def handle_memory(user_text):
    intent = detect_memory_intent(user_text)
    action = intent.get("action", "none")
    if action == "save":
        key = intent.get("key", "").strip()
        value = intent.get("value", "").strip()
        if key and value:
            set_preference(key, value)
            label = key.replace("_", " ")
            return f"Got it Boss, I'll remember your {label} is {value}."
        return "I didn't understand what to remember, Boss."
    if action == "recall":
        key = intent.get("key", "").strip()
        if key:
            value = get_preference(key)
            label = key.replace("_", " ")
            if value:
                return f"Your {label} is {value}, Boss."
            else:
                return f"I don't know your {label} yet, Boss."
        return "What should I recall, Boss?"
    if action == "recall_all":
        memory = load_memory()
        prefs = memory.get("preferences", {})
        if not prefs:
            return "I don't have anything saved about you yet, Boss."
        facts = ", ".join(f"{k.replace('_', ' ')} is {v}" for k, v in prefs.items())
        return f"Here's what I know about you Boss — {facts}."
    return None
"@
Set-Content -Path "memory_engine.py" -Value $mem -Force
Write-Host "  memory_engine.py fixed (keyword-based, no AI)" -ForegroundColor Green

# Fix 4: screen.py - dict access bug
Write-Host "Fixing screen.py..." -ForegroundColor Yellow
$screen = @"
import os
import base64
import threading
import time
import mss
from PIL import Image
from ollama import chat

SCREENSHOT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
LATEST_SCREENSHOT = os.path.join(SCREENSHOT_DIR, "latest.png")
CAPTURE_INTERVAL = 5
MAX_IMAGE_WIDTH = 1280

os.makedirs(SCREENSHOT_DIR, exist_ok=True)

_latest_screenshot_path = None
_screen_lock = threading.Lock()

def capture_screen():
    global _latest_screenshot_path
    try:
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            raw = sct.grab(monitor)
            img = Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")
            if img.width > MAX_IMAGE_WIDTH:
                ratio = MAX_IMAGE_WIDTH / img.width
                height = int(img.height * ratio)
                img = img.resize((MAX_IMAGE_WIDTH, height), Image.LANCZOS)
            img.save(LATEST_SCREENSHOT, "PNG")
            with _screen_lock:
                _latest_screenshot_path = LATEST_SCREENSHOT
            return LATEST_SCREENSHOT
    except Exception as e:
        print(f"Screen capture error: {repr(e)}")
        return None

_watcher_running = False
_watcher_thread = None

def _watcher_loop():
    while _watcher_running:
        capture_screen()
        time.sleep(CAPTURE_INTERVAL)

def start_screen_watcher():
    global _watcher_running, _watcher_thread
    if _watcher_running:
        return
    _watcher_running = True
    _watcher_thread = threading.Thread(target=_watcher_loop, daemon=True)
    _watcher_thread.start()
    print("Screen watcher started.")

def stop_screen_watcher():
    global _watcher_running
    _watcher_running = False

def image_to_base64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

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
        return response.message.content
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

def handle_screen(user_text):
    if not is_screen_question(user_text):
        return None
    return analyze_screen(question=user_text)
"@
Set-Content -Path "screen.py" -Value $screen -Force
Write-Host "  screen.py fixed (dict access bug)" -ForegroundColor Green

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  ALL FIXES APPLIED!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Now test with: python voice_sweety.py" -ForegroundColor Green
Write-Host "Say: 'Hey Sweety' -> 'What time is it'" -ForegroundColor Green
Read-Host "Press Enter to exit"