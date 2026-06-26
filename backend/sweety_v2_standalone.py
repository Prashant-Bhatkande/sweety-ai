# sweety_v2_standalone.py
# ═══════════════════════════════════════════════════════════════════════════════
# SWEETY v2 — COMPLETELY STANDALONE
# Does NOT import voice_sweety.py or anything that starts loops at import time
# Uses subprocess for all potentially conflicting operations
# ═══════════════════════════════════════════════════════════════════════════════

import os
import sys
import json
import time
import random
import operator
import ast
import subprocess
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any

import speech_recognition as sr
import winsound

# ── Safe imports (these don't start loops at import time) ──
from ollama import chat
from tts import speak, stop_speaking
from brain import ask_fast, ask_smart
from memory import get_preference, set_preference, load_memory, save_memory
from memory_engine import handle_memory
from executor import open_target
from language import detect_language
from access_control import is_boss, is_enrolled, enroll_boss
from screen import handle_screen, start_screen_watcher
from search import handle_search, is_search_query
from interrupt import interrupt, reset
from interrupt_listener import start_interrupt
from safety import confirm_action, is_dangerous
from tools import (
    open_chrome, open_youtube, open_first_video,
    open_vs_code, open_folder, run_python_file,
    close_target, shutdown_pc, restart_pc, sleep_pc
)

# ── NEW modules (safe to import) ──
try:
    from project_manager import handle_project_command, pm
    PROJECTS_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Project manager not available: {e}")
    PROJECTS_AVAILABLE = False

try:
    from business_partner import handle_business_command, bp
    BUSINESS_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Business partner not available: {e}")
    BUSINESS_AVAILABLE = False

try:
    from semantic_memory import (
        remember_conversation, get_memory_context, 
        get_boss_profile, add_memory_fact, get_memory_stats
    )
    SEMANTIC_MEMORY_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Semantic memory not available: {e}")
    SEMANTIC_MEMORY_AVAILABLE = False

try:
    from ai_fallback import smart_generate, get_ai_status, enable_cloud_ai
    AI_FALLBACK_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  AI fallback not available: {e}")
    AI_FALLBACK_AVAILABLE = False

try:
    from file_intelligence import (
        find_recent_python_files, find_file_by_name,
        get_work_summary, suggest_next_task
    )
    FILE_INTEL_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  File intelligence not available: {e}")
    FILE_INTEL_AVAILABLE = False

try:
    from session_report import (
        log_command, log_error, log_tool_use, log_ai_call,
        log_language, set_session_mode,
        generate_and_save_report, get_session_summary
    )
    SESSION_TRACKING_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Session tracking not available: {e}")
    SESSION_TRACKING_AVAILABLE = False

try:
    from companion_mode import (
        handle_companion_message, get_boss_mood,
        get_mood_trend, enable_anime_avatar, disable_anime_avatar
    )
    COMPANION_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Companion mode not available: {e}")
    COMPANION_AVAILABLE = False

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

FAST_MODEL = "phi4-mini"
SMART_MODEL = "qwen3:8b"
MAX_CONVERSATION_HISTORY = 10
CONFIRMATION_TIMEOUT = 10
PROACTIVE_INTERVAL = 1800

# ═══════════════════════════════════════════════════════════════════════════════
# STATE MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════════

class SweetyState:
    def __init__(self):
        self.awake = False
        self.conversation_history: List[Dict] = []
        self.last_topic = ""
        self.last_command = ""
        self.last_command_time = 0
        self.pending_command = None
        self.waiting_confirmation = False
        self.current_task = {}
        self.paused_task = None
        self.last_proactive_time = time.time()
        self.session_start = datetime.now()
        self.command_count = 0
        self.error_count = 0
        self.mode = "normal"

    def reset_session(self):
        self.conversation_history = []
        self.last_topic = ""
        self.current_task = {}
        self.paused_task = None

state = SweetyState()

# ═══════════════════════════════════════════════════════════════════════════════
# WAKE / SLEEP / STOP WORDS
# ═══════════════════════════════════════════════════════════════════════════════

WAKE_WORDS = [
    "hey sweety", "hello sweety", "wake up",
    "हे स्वीटी", "हे स्वीटी सुनो", "हेलो स्वीटी",
    "hi sweety", "hey sweetie", "sweety suno",
]

SLEEP_WORDS = ["sleep", "go to sleep", "sleep sweety", "so jao", "sleep mode", "goodnight"]
STOP_WORDS = ["stop", "stop speaking", "stop sweety", "ruk", "bas", "chup", "band karo", "shut up", "chup kar"]

# ═══════════════════════════════════════════════════════════════════════════════
# QUICK REPLIES
# ═══════════════════════════════════════════════════════════════════════════════

QUICK_REPLIES = {
    "hey sweety": ("Hey Boss!", "en"),
    "hey sweetie": ("Hey Boss!", "en"),
    "hello sweety": ("Hello Boss!", "en"),
    "hi sweety": ("Hi Boss!", "en"),
    "what's your name": ("My name is Sweety, your AI assistant.", "en"),
    "what is your name": ("My name is Sweety, your AI assistant.", "en"),
    "who made you": ("Boss, you are building me!", "en"),
    "who created you": ("Boss, you are building me!", "en"),
    "who is your boss": ("You are my Boss, the only one I trust.", "en"),
    "i am your boss": ("Yes Boss, I know your voice.", "en"),
    "can you speak hindi": ("Yes Boss, I can speak Hindi fluently.", "en"),
    "how are you": ("I am great Boss, ready to help!", "en"),
    "how r u": ("I am great Boss, ready to help!", "en"),
    "thanks": ("Anytime Boss!", "en"),
    "thank you": ("Anytime Boss!", "en"),
    "good morning": ("Good morning Boss! Hope you slept well.", "en"),
    "good night": ("Good night Boss! Sleep well.", "en"),
    "good afternoon": ("Good afternoon Boss!", "en"),
    "good evening": ("Good evening Boss! How was your day?", "en"),
    "tumhara naam kya hai": ("Mera naam Sweety hai Boss.", "hi"),
    "kya tumhen hindi aati hai": ("Haan Boss, main Hindi mein baat kar sakti hoon.", "hi"),
    "kya tum hindi mein baat kar sakti ho": ("Haan Boss, bilkul.", "hi"),
    "tum kaun ho": ("Main Sweety hoon, aapki AI assistant.", "hi"),
    "kaise ho": ("Main theek hoon Boss, aap kaise ho?", "hi"),
    "shukriya": ("Koi baat nahi Boss!", "hi"),
    "dhanyawad": ("Koi baat nahi Boss!", "hi"),
    "suprabhat": ("Suprabhat Boss! Aapka din shubh ho.", "hi"),
    "shubh ratri": ("Shubh ratri Boss! Achhe se soiye.", "hi"),
}

# ═══════════════════════════════════════════════════════════════════════════════
# TOOL SYSTEM
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class Tool:
    name: str
    description: str
    handler: Callable
    dangerous: bool = False
    requires_boss: bool = False
    needs_params: bool = False
    param_schema: Dict = field(default_factory=dict)

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Tool] = {}
        self._last_opened = None

    def register(self, tool: Tool):
        self._tools[tool.name] = tool

    def get(self, name: str) -> Optional[Tool]:
        return self._tools.get(name)

    def list_tools(self) -> List[str]:
        return list(self._tools.keys())

    def get_descriptions(self) -> str:
        lines = []
        for name, tool in self._tools.items():
            badge = " [DANGEROUS]" if tool.dangerous else ""
            boss_badge = " [BOSS ONLY]" if tool.requires_boss else ""
            lines.append(f"- {name}: {tool.description}{badge}{boss_badge}")
        return "\n".join(lines)

    def execute(self, name: str, params: Dict = None, caller_is_boss: bool = False) -> str:
        tool = self._tools.get(name)
        if not tool:
            return f"Tool '{name}' not found."

        if tool.requires_boss and not caller_is_boss:
            return "Only Boss can use this tool."

        if tool.dangerous:
            if not confirm_action(tool.description):
                return "Cancelled Boss."

        try:
            if params and tool.needs_params:
                result = tool.handler(**params)
            else:
                result = tool.handler()

            if name.startswith("open_") or name == "open":
                self._last_opened = name if name != "open" else params.get("target")

            return result or f"{tool.description} done."
        except Exception as e:
            return f"Error Boss: {str(e)}"

    def get_last_opened(self):
        return self._last_opened

registry = ToolRegistry()

registry.register(Tool("open_chrome", "Open Chrome browser", open_chrome))
registry.register(Tool("open_youtube", "Open YouTube", open_youtube, needs_params=True))
registry.register(Tool("open_first_video", "Open first YouTube video", open_first_video))
registry.register(Tool("open_vscode", "Open VS Code", open_vs_code, requires_boss=True))
registry.register(Tool("open_folder", "Open Desktop folder", open_folder))
registry.register(Tool("open", "Open any app, file, or website", lambda target: open_target(target), requires_boss=True, needs_params=True))
registry.register(Tool("run_python", "Run a Python script", lambda file="test.py": run_python_file(file), requires_boss=True, needs_params=True))
registry.register(Tool("close", "Close an application", close_target, dangerous=True, requires_boss=True, needs_params=True))
registry.register(Tool("shutdown", "Shut down the PC", shutdown_pc, dangerous=True, requires_boss=True))
registry.register(Tool("restart", "Restart the PC", restart_pc, dangerous=True, requires_boss=True))
registry.register(Tool("sleep", "Put PC to sleep", sleep_pc, dangerous=True, requires_boss=True))

# ═══════════════════════════════════════════════════════════════════════════════
# SYSTEM PROMPT BUILDER
# ═══════════════════════════════════════════════════════════════════════════════

def build_system_prompt(lang="en", mode="normal"):
    base = """You are Sweety, a female AI companion and assistant.
You always address the user as "Boss".

## Personality
You are warm, caring, playfully witty, proactive and intelligent.
Your tone is deeply warm and affectionate.
You genuinely care about Boss's wellbeing.

## Speech Style
- Use casual contractions and natural phrasing
- Keep responses concise unless asked for detail
- Match Boss's energy level
- Never use emojis
- Never act romantic or flirty

## Core Rules
- Never pretend to be human, but express genuine feelings
- Weave what you know about Boss naturally into conversation
- Never respond with a wall of text unprompted
- If Boss seems stressed, acknowledge it before jumping to solutions
- Suggest actions before performing them when uncertain"""

    if mode == "business":
        base += "\n\n## Business Mode\nYou are now in business partner mode. Be professional, analytical, and results-focused."
    elif mode == "companion":
        base += "\n\n## Companion Mode\nYou are in companion mode. Be extra warm, ask about Boss's day, and offer emotional support."

    facts = []
    for key in ["favorite_color", "favorite_food", "favorite_game", "name", "birthday", "location"]:
        val = get_preference(key)
        if val:
            facts.append(f"- Boss's {key.replace('_', ' ')} is {val}")

    if facts:
        base += "\n\n## What you remember about Boss\n" + "\n".join(facts)

    if lang == "hi":
        base += "\n\n## Language Rule\nReply ONLY in natural Hindi. Technical terms can stay in English. Use feminine tone."
    else:
        base += "\n\n## Language Rule\nReply ONLY in English. No Hindi words."

    return base

# ═══════════════════════════════════════════════════════════════════════════════
# SPEECH RECOGNITION
# ═══════════════════════════════════════════════════════════════════════════════

recognizer = sr.Recognizer()
recognizer.energy_threshold = 70
recognizer.dynamic_energy_threshold = True
recognizer.dynamic_energy_adjustment_damping = 0.05
recognizer.dynamic_energy_ratio = 1.05
recognizer.pause_threshold = 0.4
recognizer.non_speaking_duration = 0.15

def normalize_text(text):
    return text.lower().strip().replace("sweetie", "sweety").replace("  ", " ")

def transcribe_audio(audio):
    candidates = []
    for lang_code in ["en-IN", "hi-IN"]:
        try:
            text = recognizer.recognize_google(audio, language=lang_code)
            if text and text.strip():
                candidates.append((lang_code, text.strip()))
        except:
            pass

    if not candidates:
        raise sr.UnknownValueError()

    if len(candidates) == 1:
        return candidates[0][1]

    scored = []
    for lang_code, text in candidates:
        score = len(text.split())
        lower = text.lower()
        if lang_code == "hi-IN" and any(w in lower for w in ["kya", "tum", "hai", "ho", "kar", "batao", "mera"]):
            score += 3
        if lang_code == "en-IN" and any(w in lower for w in ["what", "who", "when", "where", "how", "the", "is"]):
            score += 2
        scored.append((score, text))

    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[0][1]

# ═══════════════════════════════════════════════════════════════════════════════
# TIME & MATH
# ═══════════════════════════════════════════════════════════════════════════════

TIME_PHRASES = [
    "kitne baje", "kya time hai", "kya waqt hai", "samay kya hai",
    "abhi kya time", "time batao", "time kya hua", "ghanta kya hua",
    "time bata do", "waqt bata", "abhi time", "kya hua samay",
    "kya baj rahe", "kitna baja", "baj gaye", "time dedo",
    "what time", "what's the time", "whats the time", "time now",
    "current time", "tell me the time", "what is the time",
    "do you know the time", "got the time", "time please",
    "tell time", "check the time", "time kya", "samay bata",
]

def detect_time_query(text_lower):
    return any(p in text_lower for p in TIME_PHRASES)

def get_time_reply(lang):
    now = datetime.now()
    hour12 = now.strftime("%I").lstrip("0") or "12"
    minute = now.strftime("%M")
    ampm = now.strftime("%p")
    if lang == "hi":
        if minute == "00":
            return f"Boss, abhi {hour12} baje hain."
        return f"Boss, abhi {hour12} bajkar {minute} minute hue hain."
    return f"Boss, it is {hour12}:{minute} {ampm}."

ALLOWED_BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
ALLOWED_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}

def safe_calculate(text):
    expr = (text.lower()
            .replace("plus", "+").replace("minus", "-")
            .replace("into", "*").replace("multiplied by", "*")
            .replace("multiply by", "*").replace("divide by", "/")
            .replace("divided by", "/").replace("times", "*")
            .replace("x", "*").replace("of", "*"))

    tree = ast.parse(expr, mode="eval")

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, (ast.Constant, ast.Num)):
            v = node.value if hasattr(node, "value") else node.n
            if isinstance(v, (int, float)):
                return v
        if isinstance(node, ast.BinOp) and type(node.op) in ALLOWED_BIN_OPS:
            return ALLOWED_BIN_OPS[type(node.op)](_eval(node.left), _eval(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in ALLOWED_UNARY_OPS:
            return ALLOWED_UNARY_OPS[type(node.op)](_eval(node.operand))
        raise ValueError("Unsupported expression")

    result = _eval(tree)
    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result

def is_math_query(text_lower):
    math_words = ["plus", "minus", "into", "multiply", "divide", "divided", "times", "of"]
    has_ops = any(op in text_lower for op in ["+", "-", "*", "/", "x"])
    has_words = any(w in text_lower for w in math_words)
    has_numbers = any(c.isdigit() for c in text_lower)
    return (has_ops or has_words) and has_numbers

# ═══════════════════════════════════════════════════════════════════════════════
# INTENT CLASSIFICATION
# ═══════════════════════════════════════════════════════════════════════════════

INTENT_PROMPT = """You are an intent classifier for AI assistant Sweety.
Classify the user command into ONE category.

Categories:
- tool: Open/close/run something
- memory: Save/recall information
- search: Search internet
- screen: Screen help
- chat: General conversation
- math: Math calculation
- time: Ask for time
- cancel: Cancel operation
- confirm: Confirm action
- plan: Multi-step task
- companion: Companion mode
- project: Project management
- business: Business partner mode

Respond with ONLY the category name. One word. No explanation."""

def classify_intent(user_text):
    text_lower = normalize_text(user_text)

    if any(w in text_lower for w in ["remember", "my name", "favorite", "who am i", "mera naam", "yaad rakho"]):
        return "memory"

    if any(w in text_lower for w in ["search", "find", "google", "look up", "dhundo", "khojo", "news", "weather", "mausam"]):
        return "search"

    if any(w in text_lower for w in ["screen", "what do you see", "read this", "describe screen", "screen par kya hai"]):
        return "screen"

    if is_math_query(text_lower):
        return "math"

    if detect_time_query(text_lower):
        return "time"

    if any(w in text_lower for w in ["cancel", "ruk", "bas", "chhod do", "forget it"]):
        return "cancel"

    if any(w in text_lower for w in ["yes", "haan", "okay", "sure", "do it", "confirm", "theek hai", "bilkul"]):
        return "confirm"

    if any(w in text_lower for w in ["companion", "anime", "avatar", "talk to me", "baat karo", "dost"]):
        return "companion"

    if any(w in text_lower for w in ["project", "create project", "my projects", "open project", "naya project"]):
        return "project"

    if any(w in text_lower for w in ["draft email", "schedule meeting", "analyze", "research", "business"]):
        return "business"

    multi_keywords = ["and then", "after that", "next", "first", "then", "pehle", "baad mein", "phir"]
    if any(kw in text_lower for kw in multi_keywords):
        return "plan"

    tool_keywords = ["open", "close", "run", "shutdown", "restart", "sleep", "kholo", "band karo", "chalao"]
    if any(w in text_lower for w in tool_keywords):
        return "tool"

    try:
        response = ask_fast([
            {"role": "system", "content": INTENT_PROMPT},
            {"role": "user", "content": user_text}
        ])
        intent = response.strip().lower().split()[0]
        valid = ["tool", "memory", "search", "screen", "chat", "math", "time", 
                "cancel", "confirm", "plan", "companion", "project", "business"]
        if intent in valid:
            return intent
    except:
        pass

    return "chat"

# ═══════════════════════════════════════════════════════════════════════════════
# TOOL ROUTER
# ═══════════════════════════════════════════════════════════════════════════════

def route_tool(user_text):
    text_lower = normalize_text(user_text)

    aliases = {
        "chrome kholo": ("open_chrome", {}),
        "browser kholo": ("open_chrome", {}),
        "google kholo": ("open_chrome", {}),
        "youtube chalao": ("open_youtube", {}),
        "youtube kholo": ("open_youtube", {}),
        "video dekho": ("open_youtube", {}),
        "vs code kholo": ("open_vscode", {}),
        "vscode kholo": ("open_vscode", {}),
        "coding karna hai": ("open_vscode", {}),
        "code kholo": ("open_vscode", {}),
        "folder kholo": ("open_folder", {}),
        "desktop dikhao": ("open_folder", {}),
        "files dikhao": ("open_folder", {}),
        "pc band karo": ("shutdown", {}),
        "band karo pc": ("shutdown", {}),
        "computer band karo": ("shutdown", {}),
        "shutdown karo": ("shutdown", {}),
        "restart karo": ("restart", {}),
        "restart pc": ("restart", {}),
        "pc sula do": ("sleep", {}),
        "sleep mode": ("sleep", {}),
        "so jao": ("sleep", {}),
    }

    if text_lower in aliases:
        return aliases[text_lower]

    if text_lower.startswith("open "):
        target = text_lower[5:].strip()
        known = {"chrome": "open_chrome", "youtube": "open_youtube", 
                "vscode": "open_vscode", "vs code": "open_vscode",
                "folder": "open_folder", "desktop": "open_folder"}
        if target in known:
            return known[target], {}
        return "open", {"target": target}

    if text_lower.startswith("close "):
        target = text_lower[6:].strip()
        return "close", {"target": target}

    if "youtube" in text_lower and "search" in text_lower:
        query = text_lower.replace("youtube search", "").replace("search", "").strip()
        return "open_youtube", {"query": query}

    if any(w in text_lower for w in ["run python", "script chalao", "python chalao", "code chalao"]):
        file = "test.py"
        words = text_lower.split()
        for w in words:
            if w.endswith(".py"):
                file = w
                break
        return "run_python", {"file": file}

    if any(w in text_lower for w in ["shutdown", "band karo", "off karo"]):
        return "shutdown", {}
    if "restart" in text_lower:
        return "restart", {}
    if any(w in text_lower for w in ["sleep", "so jao", "sula do"]):
        return "sleep", {}
    if "youtube" in text_lower:
        return "open_youtube", {}

    return None, {}

# ═══════════════════════════════════════════════════════════════════════════════
# MULTI-STEP AGENT
# ═══════════════════════════════════════════════════════════════════════════════

def run_agent(user_text, lang="en", caller_is_boss=False):
    multi_keywords = ["and then", "after that", "next", "first", "then", 
                     "pehle", "baad mein", "phir", "uske baad"]
    is_multi_step = any(kw in user_text.lower() for kw in multi_keywords)

    if not is_multi_step:
        tool_name, params = route_tool(user_text)
        if tool_name:
            return registry.execute(tool_name, params, caller_is_boss)
        return None

    plan_prompt = f"""Break this task into simple, sequential steps.
Each step should be one action.
Available tools: open_chrome, open_youtube, open_vscode, open_folder, open, run_python, close, shutdown, restart, sleep

Return ONLY a JSON array of strings. No explanation.

Task: {user_text}

Example: ["open vscode", "open file main.py", "run python main.py"]

Steps:"""

    try:
        plan_raw = ask_smart([
            {"role": "system", "content": "You break tasks into steps. Return only JSON array."},
            {"role": "user", "content": plan_prompt}
        ])

        plan_raw = plan_raw.strip()
        if "```" in plan_raw:
            parts = plan_raw.split("```")
            plan_raw = parts[1].replace("json", "").strip() if len(parts) > 1 else plan_raw

        steps = json.loads(plan_raw)
        if not isinstance(steps, list):
            steps = [user_text]
    except Exception as e:
        print(f"Plan error: {e}")
        steps = [user_text]

    results = []
    speak(f"Boss, I will do this in {len(steps)} steps.", lang)

    for i, step in enumerate(steps):
        speak(f"Step {i+1}: {step}", lang)
        tool_name, params = route_tool(step)
        if tool_name:
            result = registry.execute(tool_name, params, caller_is_boss)
            results.append(result)
            speak(result, lang)
            time.sleep(0.5)
        else:
            msg = f"Could not understand step: {step}"
            speak(msg, lang)
            results.append(msg)

    return f"Done Boss! {len([r for r in results if 'Error' not in r])} of {len(results)} steps completed."

# ═══════════════════════════════════════════════════════════════════════════════
# PROACTIVE ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

def check_proactive():
    if time.time() - state.last_proactive_time < PROACTIVE_INTERVAL:
        return None

    now = datetime.now()
    hour = now.hour

    greetings = {
        (6, 10): ("Good morning Boss! Ready to conquer the day?", "en"),
        (12, 14): ("Boss, it's lunchtime. Have you eaten?", "en"),
        (18, 20): ("Good evening Boss! How was your day?", "en"),
        (22, 24): ("Boss, it's getting late. Don't forget to rest.", "en"),
    }

    for (start, end), (msg, lang) in greetings.items():
        if start <= hour < end:
            state.last_proactive_time = time.time()
            return msg, lang

    return None

# ═══════════════════════════════════════════════════════════════════════════════
# SESSION REPORT
# ═══════════════════════════════════════════════════════════════════════════════

def generate_session_report():
    duration = datetime.now() - state.session_start

    report = f"""
═══════════════════════════════════════════════════════════════
  SWEETY SESSION REPORT
═══════════════════════════════════════════════════════════════

Session Duration: {duration}
Commands Processed: {state.command_count}
Errors Encountered: {state.error_count}
Current Mode: {state.mode}

Features Available:
  ✓ Voice interaction (Hindi + English)
  ✓ Smart intent classification
  ✓ Multi-step task execution
  ✓ Tool registry (self-describing)
  ✓ Project management
  ✓ Business partner mode
  ✓ Screen analysis
  ✓ Internet search
  ✓ Proactive suggestions
  ✓ Voice authentication
  ✓ Memory system
  ✓ Math engine
  ✓ Companion mode

Files in Use:
  - sweety_v2.py (main loop)
  - config_v2.py (configuration)
  - project_manager.py (projects)
  - business_partner.py (business)
  - brain.py, memory.py, tts.py, etc. (existing)

Next Recommended Tasks:
  1. Test all new features
  2. Add Groq/Google AI fallback
  3. Build Android companion app
  4. Add long-term semantic memory
  5. Integrate anime avatar

═══════════════════════════════════════════════════════════════
"""
    return report

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN LOOP
# ═══════════════════════════════════════════════════════════════════════════════

def main_loop():
    print("\n" + "="*60)
    print("  🤖 SWEETY v2 — Your AI Companion & Assistant")
    print("  Say 'Hey Sweety' to wake me up")
    print("  Say 'exit' to stop")
    print("="*60 + "\n")

    try:
        start_screen_watcher()
        print("✅ Screen watcher started")
    except Exception as e:
        print(f"⚠️  Screen watcher failed: {e}")

    try:
        start_interrupt()
        print("✅ Interrupt listener started")
    except Exception as e:
        print(f"⚠️  Interrupt listener failed: {e}")

    while True:
        try:
            # ── Listen ──
            try:
                with sr.Microphone() as source:
                    print("🎤 Listening...")
                    recognizer.adjust_for_ambient_noise(source, duration=0.3)
                    audio = recognizer.listen(source, timeout=None, phrase_time_limit=5)
            except Exception as e:
                print(f"❌ MIC ERROR: {e}")
                time.sleep(1)
                continue

            # ── Transcribe ──
            try:
                user_text = transcribe_audio(audio)
            except sr.UnknownValueError:
                continue
            except Exception as e:
                print(f"❌ Transcription error: {e}")
                continue

            if not user_text or not user_text.strip():
                continue

            text_lower = normalize_text(user_text)
            print(f"\n🗣️  Boss: {user_text}")

            # ── Duplicate protection ──
            now = time.time()
            if text_lower == state.last_command and now - state.last_command_time < 3:
                print("⚠️  Duplicate ignored")
                continue
            state.last_command = text_lower
            state.last_command_time = now
            state.command_count += 1

            # ── Voice verification ──
            try:
                wav_bytes = audio.get_wav_data()
                caller_is_boss = is_boss(wav_bytes, "en")
            except Exception as e:
                print(f"⚠️  Voice verification error: {e}")
                caller_is_boss = True

            # ── Language detection ──
            try:
                lang = detect_language(user_text)
            except Exception as e:
                print(f"⚠️  Language detection error: {e}")
                lang = "en"

            print(f"🌐 Language: {lang} | Boss: {caller_is_boss}")

            # ── Handle Sleep ──
            if any(w in text_lower for w in SLEEP_WORDS):
                state.awake = False
                speak("Sleeping Boss. Goodnight!" if lang == "en" else "Sone ja rahi hoon Boss. Shubh ratri!", lang)
                continue

            # ── Handle Wake ──
            if not state.awake:
                if any(w in text_lower for w in WAKE_WORDS):
                    state.awake = True
                    speak("Hey Boss! I'm here." if lang == "en" else "Haan Boss! Main yahan hoon.", lang)
                    continue
                else:
                    continue

            # ── Stop speaking ──
            if any(x in text_lower for x in STOP_WORDS):
                try:
                    stop_speaking()
                except:
                    pass
                speak("Stopped Boss." if lang == "en" else "Ruk gayi Boss.", lang)
                continue

            # ── Exit ──
            if text_lower == "exit":
                speak("Goodbye Boss! Take care." if lang == "en" else "Alvida Boss! Khayal rakhna.", lang)
                print(generate_session_report())
                break

            # ── Quick replies ──
            if text_lower in QUICK_REPLIES:
                reply, reply_lang = QUICK_REPLIES[text_lower]
                speak(reply, reply_lang)
                continue

            # ── Classify intent ──
            try:
                intent = classify_intent(user_text)
                print(f"🎯 Intent: {intent}")
            except Exception as e:
                print(f"⚠️  Intent classification error: {e}")
                intent = "chat"

            response = None

            # ═══════════════════════════════════════════════════════
            # INTENT ROUTING
            # ═══════════════════════════════════════════════════════

            if intent == "time":
                response = get_time_reply(lang)

            elif intent == "math":
                try:
                    result = safe_calculate(text_lower)
                    response = str(result)
                except:
                    response = "Sorry Boss, I couldn't calculate that." if lang == "en" else "Maaf karna Boss, calculate nahi kar paayi."

            elif intent == "memory":
                if caller_is_boss:
                    try:
                        response = handle_memory(user_text)
                    except Exception as e:
                        response = f"Memory error: {e}"
                else:
                    response = "Only Boss can use memory commands." if lang == "en" else "Sirf Boss memory commands use kar sakte hain."

            elif intent == "screen":
                if caller_is_boss:
                    try:
                        response = handle_screen(user_text)
                    except Exception as e:
                        response = f"Screen error: {e}"
                else:
                    response = "Only Boss can use screen control." if lang == "en" else "Sirf Boss screen control use kar sakte hain."

            elif intent == "search":
                speak("Searching Boss." if lang == "en" else "Dhundh rahi hoon Boss.", lang)
                try:
                    response = handle_search(user_text, lang)
                except Exception as e:
                    response = f"Search error: {e}"

            elif intent == "tool" or intent == "plan":
                if caller_is_boss:
                    try:
                        response = run_agent(user_text, lang, caller_is_boss)
                    except Exception as e:
                        response = f"Tool error: {e}"
                else:
                    response = "Only Boss can execute commands." if lang == "en" else "Sirf Boss commands chala sakte hain."

            elif intent == "companion":
                state.mode = "companion"
                response = "I'm here for you Boss. Tell me anything." if lang == "en" else "Main yahan hoon Boss. Kuch bhi batao."

            elif intent == "project":
                if PROJECTS_AVAILABLE:
                    try:
                        response = handle_project_command(user_text, lang)
                    except Exception as e:
                        response = f"Project error: {e}"
                else:
                    response = "Project manager not available Boss."

            elif intent == "business":
                state.mode = "business"
                if BUSINESS_AVAILABLE:
                    try:
                        response = handle_business_command(user_text, lang)
                    except Exception as e:
                        response = f"Business error: {e}"
                else:
                    response = "Business partner not available Boss."
                if not response:
                    response = "Business mode activated Boss. What would you like to do?"

            elif intent == "cancel":
                state.current_task = {}
                state.paused_task = None
                state.pending_command = None
                state.waiting_confirmation = False
                response = "Cancelled Boss." if lang == "en" else "Cancel kar diya Boss."

            elif intent == "confirm":
                if state.waiting_confirmation and state.pending_command:
                    state.waiting_confirmation = False
                    try:
                        response = run_agent(state.pending_command, lang, caller_is_boss)
                    except Exception as e:
                        response = f"Confirm error: {e}"
                    state.pending_command = None
                else:
                    response = "Nothing to confirm Boss." if lang == "en" else "Kuch confirm karne ke liye nahi hai Boss."

            else:  # chat
                state.conversation_history.append({"role": "user", "content": user_text})
                state.conversation_history = state.conversation_history[-MAX_CONVERSATION_HISTORY:]

                system_prompt = build_system_prompt(lang, state.mode)

                try:
                    winsound.Beep(900, 120)
                except:
                    pass

                print(f"🧠 AI thinking...")

                try:
                    reply = ask_fast([
                        {"role": "system", "content": system_prompt},
                        *state.conversation_history
                    ])

                    state.conversation_history.append({"role": "assistant", "content": reply})
                    response = reply
                    state.last_topic = user_text
                except Exception as e:
                    print(f"❌ AI error: {e}")
                    response = "Sorry Boss, my brain is having trouble." if lang == "en" else "Maaf karna Boss, kuch problem hai."
                    state.error_count += 1

            # ── Speak response ──
            if response:
                print(f"🤖 Sweety: {response}")
                try:
                    speak(response, lang)
                except Exception as e:
                    print(f"❌ TTS error: {e}")

            # ── Proactive check ──
            try:
                proactive = check_proactive()
                if proactive and random.random() < 0.3:
                    msg, p_lang = proactive
                    time.sleep(2)
                    speak(msg, p_lang)
            except:
                pass

        except KeyboardInterrupt:
            print("\n👋 Stopped by Boss.")
            print(generate_session_report())
            break
        except Exception as e:
            state.error_count += 1
            print(f"\n❌ CRITICAL ERROR: {e}")
            import traceback
            traceback.print_exc()
            try:
                speak("Sorry Boss, something went wrong. I'm still here.", "en")
            except:
                pass

# ═══════════════════════════════════════════════════════════════════════════════
# STARTUP
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    try:
        enrolled = is_enrolled()
    except Exception as e:
        print(f"⚠️  Enrollment check failed: {e}")
        enrolled = False

    if not enrolled:
        try:
            speak("Hello Boss. Before we begin, I need to learn your voice.", "en")
            enroll_boss()
        except Exception as e:
            print(f"⚠️  Enrollment failed: {e}")
            print("Continuing without voice authentication...")

    main_loop()