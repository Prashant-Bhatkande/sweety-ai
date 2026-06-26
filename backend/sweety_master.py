# sweety_master.py
# ═══════════════════════════════════════════════════════════════════════════════
# SWEETY MASTER - Complete Integration (Fixed)
# Does NOT import voice_sweety.py (it starts its own loop at module level)
# Instead checks file existence and runs the correct version directly
# ═══════════════════════════════════════════════════════════════════════════════

import os
import sys
import subprocess

# ── Ensure all paths are available ──
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# ═══════════════════════════════════════════════════════════════════════════════
# MODULE AVAILABILITY CHECKS (without importing voice_sweety!)
# ═══════════════════════════════════════════════════════════════════════════════

MODULE_STATUS = {}

def check_module(name, import_path):
    """Check if a module is available by trying to import it."""
    try:
        __import__(import_path)
        MODULE_STATUS[name] = "Available"
        return True
    except ImportError as e:
        MODULE_STATUS[name] = f"Missing: {str(e)[:50]}"
        return False

def check_file_exists(filename):
    """Check if a Python file exists without importing it."""
    filepath = os.path.join(backend_dir, filename)
    exists = os.path.exists(filepath)
    MODULE_STATUS[filename] = "Available" if exists else "Missing"
    return exists

# Core modules (check by import)
core_modules = {
    "brain": "brain",
    "memory": "memory",
    "tts": "tts",
    "tools": "tools",
    "language": "language",
    "access_control": "access_control",
    "screen": "screen",
    "search": "search",
    "interrupt": "interrupt",
    "interrupt_listener": "interrupt_listener",
    "safety": "safety",
    "executor": "executor",
    "planner": "planner",
}

# Check core modules
print("\n" + "="*60)
print("  SWEETY MASTER - Module Check")
print("="*60 + "\n")

print("Core Modules:")
for name, path in core_modules.items():
    check_module(name, path)
    status = "✅" if "Available" in MODULE_STATUS[name] else "❌"
    print(f"  {status} {name}: {MODULE_STATUS[name]}")

# Check files (without importing - voice_sweety starts its own loop!)
print("\nCore Files:")
core_files = ["voice_sweety.py", "wakeword_sweety.py", "mic_recorder.py", 
              "boss_voiceprint.py", "confirm.py", "server.py", "api.py"]
for filename in core_files:
    exists = check_file_exists(filename)
    status = "✅" if exists else "❌"
    print(f"  {status} {filename}")

# New v2 modules (check by import)
print("\nV2 Modules:")
v2_modules = {
    "config_v2": "config_v2",
    "project_manager": "project_manager",
    "business_partner": "business_partner",
    "semantic_memory": "semantic_memory",
    "ai_fallback": "ai_fallback",
    "file_intelligence": "file_intelligence",
    "session_report": "session_report",
    "companion_mode": "companion_mode",
}

for name, path in v2_modules.items():
    check_module(name, path)
    status = "✅" if "Available" in MODULE_STATUS[name] else "❌"
    print(f"  {status} {name}: {MODULE_STATUS[name]}")

# Check v2 files
print("\nV2 Files:")
v2_files = ["sweety_v2.py", "config_v2.py", "project_manager.py", 
            "business_partner.py", "semantic_memory.py", "ai_fallback.py",
            "file_intelligence.py", "session_report.py", "companion_mode.py"]
for filename in v2_files:
    exists = check_file_exists(filename)
    status = "✅" if exists else "❌"
    print(f"  {status} {filename}")

# ═══════════════════════════════════════════════════════════════════════════════
# FEATURE MATRIX
# ═══════════════════════════════════════════════════════════════════════════════

print("\n" + "="*60)
print("  Feature Matrix")
print("="*60 + "\n")

features = {
    "Voice Interaction (Original)": check_file_exists("voice_sweety.py"),
    "Hindi/English Bilingual": "language" in MODULE_STATUS and "Available" in MODULE_STATUS["language"],
    "Wake Word Detection": check_file_exists("wakeword_sweety.py"),
    "Voice Authentication": "access_control" in MODULE_STATUS and "Available" in MODULE_STATUS["access_control"],
    "Screen Analysis": "screen" in MODULE_STATUS and "Available" in MODULE_STATUS["screen"],
    "Internet Search": "search" in MODULE_STATUS and "Available" in MODULE_STATUS["search"],
    "Tool Execution": "tools" in MODULE_STATUS and "Available" in MODULE_STATUS["tools"],
    "Safety Confirmations": "safety" in MODULE_STATUS and "Available" in MODULE_STATUS["safety"],
    "Memory (Preferences)": "memory" in MODULE_STATUS and "Available" in MODULE_STATUS["memory"],
    "Math Engine": True,
    "Time Queries": True,
    "Multi-Step Agent": check_file_exists("sweety_v2.py"),
    "Project Management": "project_manager" in MODULE_STATUS and "Available" in MODULE_STATUS["project_manager"],
    "Business Partner": "business_partner" in MODULE_STATUS and "Available" in MODULE_STATUS["business_partner"],
    "Semantic Memory": "semantic_memory" in MODULE_STATUS and "Available" in MODULE_STATUS["semantic_memory"],
    "AI Fallback (Groq/Google)": "ai_fallback" in MODULE_STATUS and "Available" in MODULE_STATUS["ai_fallback"],
    "File Intelligence": "file_intelligence" in MODULE_STATUS and "Available" in MODULE_STATUS["file_intelligence"],
    "Session Tracking": "session_report" in MODULE_STATUS and "Available" in MODULE_STATUS["session_report"],
    "Companion Mode (Mood)": "companion_mode" in MODULE_STATUS and "Available" in MODULE_STATUS["companion_mode"],
    "Proactive Suggestions": check_file_exists("sweety_v2.py"),
    "Anime Avatar": "companion_mode" in MODULE_STATUS and "Available" in MODULE_STATUS["companion_mode"],
}

for feature, available in features.items():
    status = "✅" if available else "⏳"
    print(f"  {status} {feature}")

# ═══════════════════════════════════════════════════════════════════════════════
# RUNNER - Run the correct version without importing voice_sweety
# ═══════════════════════════════════════════════════════════════════════════════

print("\n" + "="*60)
print("  Starting Sweety")
print("="*60 + "\n")

def run_original():
    """Run original voice_sweety.py using subprocess (avoids import loop issue)."""
    print("Starting original voice_sweety.py...")
    subprocess.run([sys.executable, "voice_sweety.py"], cwd=backend_dir)

def run_v2():
    """Run sweety_v2.py using subprocess."""
    print("Starting sweety_v2.py (enhanced)...")
    subprocess.run([sys.executable, "sweety_v2.py"], cwd=backend_dir)

def run_version(version="auto"):
    """
    Run Sweety with selected version.

    Args:
        version: "auto" | "original" | "v2"
            - auto: Use v2 if available, else original
            - original: Force original voice_sweety.py
            - v2: Force v2 version
    """
    v2_exists = check_file_exists("sweety_v2.py")
    original_exists = check_file_exists("voice_sweety.py")

    if version == "auto":
        if v2_exists:
            print("Auto-selected: v2 (enhanced)")
            run_v2()
        elif original_exists:
            print("Auto-selected: original (v2 not found)")
            run_original()
        else:
            print("ERROR: No Sweety version found!")
            print("Please ensure voice_sweety.py or sweety_v2.py exists.")
    elif version == "original":
        if original_exists:
            run_original()
        else:
            print("ERROR: voice_sweety.py not found!")
    elif version == "v2":
        if v2_exists:
            run_v2()
        else:
            print("ERROR: sweety_v2.py not found!")
    else:
        print(f"ERROR: Unknown version: {version}")
        print("Use: 'auto', 'original', or 'v2'")

if __name__ == "__main__":
    # Check command line arguments
    if len(sys.argv) > 1:
        version = sys.argv[1]
        run_version(version)
    else:
        run_version("auto")