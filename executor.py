# ─────────────────────────────────────────────────────────────────────────────
# executor.py
# Opens any app, website, or service Boss requests.
#
# Priority:
#   1. Known web services — go directly to URL
#   2. Known apps — open via system command
#   3. Unknown — search Windows for installed app
#   4. Not found anywhere — open Chrome and search for it
# ─────────────────────────────────────────────────────────────────────────────

import os
import subprocess
import webbrowser


# ─────────────────────────────────────────────
# Known web services — direct URLs
# ─────────────────────────────────────────────
WEB = {
    "youtube":            "https://youtube.com",
    "chrome":             "https://google.com",
    "google":             "https://google.com",
    "gmail":              "https://mail.google.com",
    "chatgpt":            "https://chat.openai.com",
    "claude":             "https://claude.ai",
    "netflix":            "https://netflix.com",
    "spotify":            "https://open.spotify.com",
    "instagram":          "https://instagram.com",
    "twitter":            "https://twitter.com",
    "x":                  "https://x.com",
    "facebook":           "https://facebook.com",
    "whatsapp web":       "https://web.whatsapp.com",
    "github":             "https://github.com",
    "stackoverflow":      "https://stackoverflow.com",
    "reddit":             "https://reddit.com",
    "amazon":             "https://amazon.in",
    "flipkart":           "https://flipkart.com",
    "swiggy":             "https://swiggy.com",
    "zomato":             "https://zomato.com",
    "maps":               "https://maps.google.com",
    "google maps":        "https://maps.google.com",
    "drive":              "https://drive.google.com",
    "google drive":       "https://drive.google.com",
    "docs":               "https://docs.google.com",
    "sheets":             "https://sheets.google.com",
    "translate":          "https://translate.google.com",
    "news":               "https://news.google.com",
    "weather":            "https://weather.com",
    "paytm":              "https://paytm.com",
    "phonepe":            "https://phonepe.com",
}


# ─────────────────────────────────────────────
# Known installed apps — system commands
# ─────────────────────────────────────────────
APPS = {
    "calculator":         "calc",
    "notepad":            "notepad",
    "paint":              "mspaint",
    "cmd":                "cmd",
    "terminal":           "wt",
    "powershell":         "powershell",
    "explorer":           "explorer",
    "file manager":       "explorer",
    "files":              "explorer",
    "this pc":            "explorer ::{20D04FE0-3AEA-1069-A2D8-08002B30309D}",
    "my computer":        "explorer ::{20D04FE0-3AEA-1069-A2D8-08002B30309D}",
    "my pc":              "explorer ::{20D04FE0-3AEA-1069-A2D8-08002B30309D}",
    "desktop":            "explorer ::{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}",
    "downloads":          "explorer ::{374DE290-123F-4565-9164-39C4925E467B}",
    "documents":          "explorer ::{A8CDFF1C-4878-43be-B5FD-F8091C1C60D0}",
    "pictures":           "explorer ::{3ADD1653-EB32-4cb0-BBD7-DFA0ABB5ACCA}",
    "music":              "explorer ::{1CF1260C-4DD0-4ebb-811F-33C572699FDE}",
    "videos":             "explorer ::{A0953C92-50DC-43bf-BE83-3742FED03C9C}",
    "task manager":       "taskmgr",
    "control panel":      "control",
    "settings":           "ms-settings:",
    "camera":             "microsoft.windows.camera:",
    "photos":             "ms-photos:",
    "clock":              "ms-clock:",
    "calendar":           "outlookcal:",
    "mail":               "outlookmail:",
    "store":              "ms-windows-store:",
    "vs code":            "code",
    "vscode":             "code",
    "visual studio code": "code",
    "vlc":                "vlc",
    "spotify":            "spotify",
    "discord":            "discord",
    "steam":              "steam",
    "obs":                "obs64",
    "blender":            "blender",
    "whatsapp":           "shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App",
    "telegram":           "shell:AppsFolder\\TelegramMessengerLLP.TelegramDesktop_t4vj0pshhgkwm!Telegram",
    "excel":              "excel",
    "word":               "winword",
    "powerpoint":         "powerpnt",
    "outlook":            "outlook",
    "chrome":             "chrome",
    "firefox":            "firefox",
    "edge":               "msedge",
    "recycle bin":        "explorer ::{645FF040-5081-101B-9F08-00AA002F954E}",
    "network":            "explorer ::{F02C1A0D-BE21-4350-88B0-7367FC96EF3C}",
}


# ─────────────────────────────────────────────
# Search Windows registry for installed apps
# ─────────────────────────────────────────────
def find_app_in_registry(app_name):
    try:
        result = subprocess.run(
            ["powershell", "-Command",
             f"Get-Command '{app_name}' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source"],
            capture_output=True, text=True, timeout=3
        )
        path = result.stdout.strip()
        if path and os.path.exists(path):
            return path
    except:
        pass
    return None


def find_app_in_start_menu(app_name):
    search_dirs = [
        os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs"),
        r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs",
    ]
    app_lower = app_name.lower()
    for directory in search_dirs:
        if not os.path.exists(directory):
            continue
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.lower().endswith(".lnk") and app_lower in file.lower():
                    return os.path.join(root, file)
    return None


def search_on_chrome(query):
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    webbrowser.open(url)
    return f"Couldn't find {query} installed Boss, searching on Chrome."


# ─────────────────────────────────────────────
# Main open function
# ─────────────────────────────────────────────
def open_target(target):
    if not target:
        return "What should I open Boss?"

    target_clean = target.lower().strip()

    # ── 1. Known web service ──────────────────
    if target_clean in WEB:
        webbrowser.open(WEB[target_clean])
        return f"Opening {target} Boss."

    # ── 2. Known app ──────────────────────────
    if target_clean in APPS:
        cmd = APPS[target_clean]
        try:
            if (cmd.startswith("shell:") or
                cmd.startswith("ms-") or
                cmd.startswith("microsoft.") or
                cmd.startswith("explorer") or
                cmd.startswith("outlook")):
                subprocess.Popen(cmd, shell=True)
            else:
                subprocess.Popen(cmd)
            return f"Opening {target} Boss."
        except Exception as e:
            print(f"APPS launch error: {e}")

    # ── 3. Try direct subprocess (app in PATH) ─
    try:
        subprocess.Popen(target_clean)
        return f"Opening {target} Boss."
    except:
        pass

    # ── 4. Search Windows registry ────────────
    path = find_app_in_registry(target_clean)
    if path:
        try:
            subprocess.Popen([path])
            return f"Opening {target} Boss."
        except:
            pass

    # ── 5. Search Start Menu shortcuts ────────
    shortcut = find_app_in_start_menu(target_clean)
    if shortcut:
        try:
            os.startfile(shortcut)
            return f"Opening {target} Boss."
        except:
            pass

    # ── 6. Nothing found — search on Chrome ───
    return search_on_chrome(target)