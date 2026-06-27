import re
from langdetect import detect

DEVANAGARI = re.compile(r'[\u0900-\u097F]')

STRONG_ENGLISH = {
    "what", "who", "when", "where", "why", "how", "is", "are", "was", "were",
    "can", "will", "would", "should", "could", "does", "do", "did", "has", "have",
    "the", "a", "an", "in", "on", "at", "to", "for", "of", "and", "or", "but",
    "tell", "explain", "show", "give", "make", "open", "run", "find", "search",
    "my", "your", "their", "this", "that", "which", "i", "you", "he", "she",
    "python", "code", "program", "computer", "internet", "youtube", "google",
    "time", "today", "tomorrow", "yes", "no", "please", "thanks", "okay", "ok",
    "hello", "hi", "hey", "bye", "good", "bad", "new", "old", "best", "help",
}

STRONG_HINDI = {
    "kya", "kaise", "kaun", "kab", "kahan", "kyun", "kyunki",
    "mera", "meri", "mere", "mujhe", "main", "mai", "hum",
    "hai", "hain", "ho", "tha", "thi",
    "aur", "ya", "lekin", "par", "toh", "bhi",
    "kar", "karo", "karna", "karte", "karta", "karti",
    "batao", "bata", "bolo", "bol", "suno", "sun",
    "haan", "nahi", "theek", "accha", "acha",
    "abhi", "kal", "aaj", "kitne", "kitna",
    "kholo", "chala", "chalu", "band", "ruk",
    "mujhko", "tumhe", "tumhara", "tumhari", "apna", "apni",
    "yaar", "bhai", "dost",
    "pe", "se", "ko", "ne", "ka", "ki", "ke",
}


def detect_language(text):
    if not text or not text.strip():
        return "en"

    text_lower = text.lower().strip()

    # Layer 1 — Devanagari script = definitely Hindi
    if DEVANAGARI.search(text):
        return "hi"

    # Layer 2 — keyword scoring
    words    = set(text_lower.split())
    en_score = len(words & STRONG_ENGLISH)
    hi_score = len(words & STRONG_HINDI)

    if en_score > hi_score:
        return "en"
    if hi_score > en_score:
        return "hi"

    # Layer 3 — langdetect tiebreaker
    try:
        result = detect(text)
        return "hi" if result == "hi" else "en"
    except:
        return "en"


def get_language_instruction(language):
    if language == "hi":
        return """
## Language Rule
Boss spoke Hindi. Reply ONLY in natural Hindi.
Technical terms like Python, YouTube, Google can stay in English.
Use feminine tone. Keep it short and natural.
"""
    return """
## Language Rule
Boss spoke English. Reply ONLY in English.
Never use Hindi words. Keep it short and direct.
"""