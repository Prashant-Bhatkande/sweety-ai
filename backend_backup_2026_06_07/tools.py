import os
import subprocess
import webbrowser


def open_chrome():
    webbrowser.open("https://www.google.com")
    return "Opening Chrome"


def open_youtube():
    webbrowser.open("https://www.youtube.com")
    return "Opening YouTube"


def open_vs_code():
    try:
        subprocess.Popen("code")
        return "Opening VS Code"
    except:
        return "VS Code not found in PATH"


def open_folder():
    path = os.path.expanduser("~/Desktop")
    os.startfile(path)
    return "Opening Desktop folder"


def run_python_file(file_path):
    try:
        result = subprocess.run(
            ["python", file_path],
            capture_output=True,
            text=True
        )
        return result.stdout if result.stdout else "Executed"
    except Exception as e:
        return str(e)


def handle_tool(command):
    command = command.lower()

    if "open chrome" in command:
        return open_chrome()

    if "open youtube" in command:
        return open_youtube()

    if "open vs code" in command:
        return open_vs_code()

    if "open folder" in command:
        return open_folder()

    if "run python" in command:
        return run_python_file("test.py")

    return None