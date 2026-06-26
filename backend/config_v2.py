# config.py
# ═══════════════════════════════════════════════════════════════════════════════
# SWEETY CONFIGURATION v2
# Central configuration for all modules
# ═══════════════════════════════════════════════════════════════════════════════

import os

# ── Base Paths ──
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PROJECTS_DIR = os.path.join(DATA_DIR, "projects")
LOGS_DIR = os.path.join(DATA_DIR, "logs")
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")

# Ensure directories exist
for d in [DATA_DIR, PROJECTS_DIR, LOGS_DIR, SCREENSHOT_DIR]:
    os.makedirs(d, exist_ok=True)

# ── Identity ──
MODEL_NAME = "qwen3:8b"
ASSISTANT_NAME = "Sweety"
OWNER_NAME = "Boss"

# ── AI Models (Local + Fallback) ──
MODELS = {
    "fast": {
        "name": "phi4-mini",
        "provider": "ollama",
        "temperature": 0.15,
        "max_tokens": 100,
        "use_for": ["intent", "routing", "quick_tasks"]
    },
    "smart": {
        "name": "qwen3:8b",
        "provider": "ollama",
        "temperature": 0.7,
        "max_tokens": 500,
        "use_for": ["chat", "planning", "coding", "analysis"]
    },
    "vision": {
        "name": "llava",
        "provider": "ollama",
        "use_for": ["screen_analysis", "image_description"]
    },
    # Fallback brains (cloud) — add API keys when ready
    "fallback_groq": {
        "name": "llama3-70b-8192",
        "provider": "groq",
        "api_key": os.getenv("GROQ_API_KEY", ""),
        "enabled": False,  # Set True when you have API key
        "use_for": ["fallback_when_local_fails"]
    },
    "fallback_google": {
        "name": "gemini-pro",
        "provider": "google",
        "api_key": os.getenv("GOOGLE_API_KEY", ""),
        "enabled": False,
        "use_for": ["fallback_when_local_fails"]
    }
}

# ── Memory ──
MEMORY_FILE = os.path.join(DATA_DIR, "memory.json")
CONVERSATION_HISTORY_LIMIT = 10
LONG_TERM_MEMORY_FILE = os.path.join(DATA_DIR, "long_term_memory.json")

# ── Voice Settings ──
VOICE = {
    "en": "en-IN-NeerjaNeural",
    "hi": "hi-IN-SwaraNeural",
    "rate": "+15%",  # Speech rate
}

# ── Safety ──
SAFETY = {
    "voice_similarity_threshold": 0.60,
    "enroll_samples": 5,
    "confirmation_timeout": 10,
    "dangerous_actions": [
        "shutdown", "restart", "sleep", "delete", "remove",
        "format", "uninstall", "kill", "terminate"
    ],
    "boss_only_tools": [
        "shutdown", "restart", "sleep", "close",
        "run_python", "open_vscode", "delete"
    ]
}

# ── Screen ──
SCREEN = {
    "capture_interval": 5,
    "max_image_width": 1280,
    "enabled": True
}

# ── Proactive ──
PROACTIVE = {
    "enabled": True,
    "min_interval_seconds": 1800,  # 30 min
    "greetings": {
        "morning": {"hour_range": (6, 10), "message": "Good morning Boss! Ready to conquer the day?"},
        "lunch": {"hour_range": (12, 14), "message": "Boss, it's lunchtime. Have you eaten?"},
        "evening": {"hour_range": (18, 20), "message": "Good evening Boss! How was your day?"},
        "night": {"hour_range": (22, 24), "message": "Boss, it's getting late. Don't forget to rest."}
    }
}

# ── Companion Mode ──
COMPANION = {
    "enabled": True,
    "avatar_path": os.path.join(BASE_DIR, "assets", "avatar"),
    "personality_depth": "warm_and_caring",  # warm_and_caring | professional | playful
    "check_in_interval_hours": 2
}

# ── Project Management ──
PROJECTS = {
    "auto_track": True,  # Track files opened via Sweety
    "default_editor": "vscode",
    "templates": {
        "python": {
            "folders": ["src", "tests", "docs"],
            "files": ["README.md", "requirements.txt", ".gitignore"]
        },
        "web": {
            "folders": ["css", "js", "images"],
            "files": ["index.html", "style.css", "script.js"]
        },
        "flutter": {
            "folders": ["lib", "assets", "test"],
            "files": ["pubspec.yaml", "README.md"]
        }
    }
}

# ── Business Partner Mode ──
BUSINESS = {
    "enabled": True,
    "features": ["email_draft", "meeting_schedule", "data_analysis", "research"]
}

# ── Android Connection (Future) ──
ANDROID = {
    "enabled": False,
    "server_port": 8765,
    "websocket_url": "ws://localhost:8765"
}

# ── Logging ──
LOG_FILE = os.path.join(LOGS_DIR, "sweety.log")
LOG_LEVEL = "INFO"  # DEBUG | INFO | WARNING | ERROR

# ── Audio ──
AUDIO = {
    "sample_rate": 16000,
    "device_index": 1,
    "phrase_time_limit": 5,
    "energy_threshold": 70,
    "pause_threshold": 0.4
}

# ── Development ──
DEV_MODE = os.getenv("SWEETY_DEV", "false").lower() == "true"