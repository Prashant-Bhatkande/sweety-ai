# tools_v2.py
# Upgraded tools using the registry system

import os
import subprocess
import webbrowser
import time
from tool_registry import ToolRegistry, Tool
from executor import open_target
from safety import confirm_action

# ── Import your existing tool functions ──
from tools import (
    open_chrome, open_youtube, open_first_video,
    open_vs_code, open_folder, run_python_file,
    close_target, shutdown_pc, restart_pc, sleep_pc
)

# ── Create global registry ──
registry = ToolRegistry()

# ── Register all tools ──

registry.register(Tool(
    name="open_chrome",
    description="Open Google Chrome browser",
    parameters={"type": "object", "properties": {}},
    handler=lambda: open_chrome()
))

registry.register(Tool(
    name="open_youtube",
    description="Open YouTube, optionally search for a video",
    parameters={
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search query (optional)"}
        }
    },
    handler=lambda query=None: open_youtube(query)
))

registry.register(Tool(
    name="open_vscode",
    description="Open Visual Studio Code",
    parameters={"type": "object", "properties": {}},
    handler=lambda: open_vs_code(),
    requires_boss=True
))

registry.register(Tool(
    name="open_folder",
    description="Open Desktop folder",
    parameters={"type": "object", "properties": {}},
    handler=lambda: open_folder()
))

registry.register(Tool(
    name="open_target",
    description="Open any app, website, or file by name",
    parameters={
        "type": "object",
        "properties": {
            "target": {"type": "string", "description": "Name or path to open"}
        },
        "required": ["target"]
    },
    handler=lambda target: open_target(target),
    requires_boss=True
))

registry.register(Tool(
    name="run_python",
    description="Run a Python script file",
    parameters={
        "type": "object",
        "properties": {
            "file": {"type": "string", "description": "Path to Python file"}
        },
        "required": ["file"]
    },
    handler=lambda file: run_python_file(file),
    requires_boss=True
))

registry.register(Tool(
    name="close",
    description="Close a running application",
    parameters={
        "type": "object",
        "properties": {
            "target": {"type": "string", "description": "App name to close"}
        },
        "required": ["target"]
    },
    handler=lambda target: close_target({"target": target}),
    dangerous=True,
    requires_boss=True
))

registry.register(Tool(
    name="shutdown",
    description="Shut down the computer",
    parameters={"type": "object", "properties": {}},
    handler=lambda: shutdown_pc(),
    dangerous=True,
    requires_boss=True
))

registry.register(Tool(
    name="restart",
    description="Restart the computer",
    parameters={"type": "object", "properties": {}},
    handler=lambda: restart_pc(),
    dangerous=True,
    requires_boss=True
))

registry.register(Tool(
    name="sleep",
    description="Put computer to sleep",
    parameters={"type": "object", "properties": {}},
    handler=lambda: sleep_pc(),
    dangerous=True,
    requires_boss=True
))

# ── Main handler for voice_sweety.py ──
def handle_tool_v2(user_text: str, caller_is_boss: bool = False) -> str:
    """
    New tool handler that uses the registry.
    Returns tool result or None if no tool matches.
    """
    # First, try simple keyword matching (fast)
    text_lower = user_text.lower().strip()
    
    # Direct mappings
    if text_lower in ["open chrome", "chrome kholo", "browser kholo"]:
        return registry.execute("open_chrome", {}, caller_is_boss)
    
    if "youtube" in text_lower:
        if "search" in text_lower:
            query = text_lower.replace("youtube search", "").replace("search", "").strip()
            return registry.execute("open_youtube", {"query": query}, caller_is_boss)
        return registry.execute("open_youtube", {}, caller_is_boss)
    
    if any(x in text_lower for x in ["vs code", "vscode", "coding"]):
        return registry.execute("open_vscode", {}, caller_is_boss)
    
    if any(x in text_lower for x in ["folder", "desktop", "files"]):
        return registry.execute("open_folder", {}, caller_is_boss)
    
    if text_lower.startswith("open "):
        target = text_lower.replace("open", "", 1).strip()
        return registry.execute("open_target", {"target": target}, caller_is_boss)
    
    if text_lower.startswith("close "):
        target = text_lower.replace("close", "", 1).strip()
        return registry.execute("close", {"target": target}, caller_is_boss)
    
    if any(x in text_lower for x in ["shutdown", "pc band karo", "band karo pc"]):
        return registry.execute("shutdown", {}, caller_is_boss)
    
    if any(x in text_lower for x in ["restart", "restart karo"]):
        return registry.execute("restart", {}, caller_is_boss)
    
    if any(x in text_lower for x in ["sleep", "so jao", "sleep mode"]):
        return registry.execute("sleep", {}, caller_is_boss)
    
    if "run python" in text_lower or "script chalao" in text_lower:
        file = "test.py"  # default
        return registry.execute("run_python", {"file": file}, caller_is_boss)
    
    # No tool matched
    return None