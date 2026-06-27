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
