# ─────────────────────────────────────────────────────────────────────────────
# search.py
# Internet search for Sweety — 3 layer system.
#
# Layer 1 — DuckDuckGo instant answers (weather, definitions, calculations)
# Layer 2 — DuckDuckGo web search + AI summary
# Layer 3 — AI answers from own knowledge if offline
# ─────────────────────────────────────────────────────────────────────────────

import re
import requests

from ddgs import DDGS

from brain import ask_fast

# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────
MAX_RESULTS     = 3      # number of search results to fetch
MAX_TEXT_LENGTH = 300    # max chars per result to send to AI
TIMEOUT         = 6      # seconds before giving up on search

# ─────────────────────────────────────────────
# Intent detection — is Boss asking to search?
# ─────────────────────────────────────────────
SEARCH_TRIGGERS_EN = {
    "search", "find", "look up", "lookup", "google", "what is", "what are",
    "who is", "who are", "where is", "when is", "how much", "how many",
    "latest", "news", "price", "cost", "weather", "score", "result",
    "tell me about", "do you know", "current", "today", "now", "live",
    "stock", "rate", "update", "recent", "new", "trending",
}

SEARCH_TRIGGERS_HI = {
    "dhundo", "khojo", "search karo", "batao", "kya hai", "kaun hai",
    "kahan hai", "kab hai", "kitna", "kitne", "news", "khabar",
    "price", "rate", "mausam", "weather", "aaj", "abhi", "live",
    "latest", "nayi", "naya", "score", "result", "trend",
}


def is_search_query(text):
    """Returns True if Boss is asking to search the internet."""
    text_lower = text.lower().strip()
    words      = set(text_lower.split())

    # Check single word triggers
    if words & SEARCH_TRIGGERS_EN:
        return True
    if words & SEARCH_TRIGGERS_HI:
        return True

    # Check phrase triggers
    phrase_triggers = [
        "what is", "what are", "who is", "who are", "where is",
        "tell me about", "do you know about", "search for",
        "look up", "find out", "kya hai", "kaun hai", "kahan hai",
        "ke baare mein", "ke bare mein", "news kya hai",
        "kya chal raha", "latest news", "abhi kya",
    ]
    if any(trigger in text_lower for trigger in phrase_triggers):
        return True

    return False


# ─────────────────────────────────────────────
# Clean text — remove HTML, URLs, extra spaces
# ─────────────────────────────────────────────
def clean_text(text):
    if not text:
        return ""
    text = re.sub(r'<[^>]+>', ' ', text)          # remove HTML tags
    text = re.sub(r'http\S+', '', text)            # remove URLs
    text = re.sub(r'\s+', ' ', text)               # collapse spaces
    return text.strip()[:MAX_TEXT_LENGTH]


# ─────────────────────────────────────────────
# Layer 1 — DuckDuckGo instant answer
# ─────────────────────────────────────────────
def get_instant_answer(query):
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(
                query,
                max_results=1,
                safesearch="moderate",
            ))
            if results:
                text = clean_text(results[0].get("body", ""))
                if text and len(text) > 20:
                    return text
    except Exception as e:
        print(f"Instant answer error: {e}")
    return None


# ─────────────────────────────────────────────
# Layer 2 — DuckDuckGo web search
# ─────────────────────────────────────────────
def web_search(query):
    """
    Full web search — returns top results as combined text.
    """
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(
                query,
                max_results=MAX_RESULTS,
                safesearch="moderate",
            ))

        if not results:
            return None

        combined = []
        for r in results:
            title = clean_text(r.get("title", ""))
            body  = clean_text(r.get("body",  ""))
            if title or body:
                combined.append(f"{title}. {body}")

        return " | ".join(combined) if combined else None

    except Exception as e:
        print(f"Web search error: {e}")
        return None


# ─────────────────────────────────────────────
# Summarize search results with AI
# ─────────────────────────────────────────────
def summarize_results(query, raw_text, lang="en"):
    """
    Ask AI to summarize search results in a voice-friendly way.
    """
    if lang == "hi":
        prompt = f"""Yeh search results hain query ke liye: "{query}"

Results:
{raw_text}

In results ko 2-3 chhote sentences mein summarize karo.
Hindi mein jawab do. Natural bolne wali bhasha use karo.
Koi URLs mat batao. Koi bullet points mat use karo.
Sweety ki tarah bolo — Boss ko directly jawab do."""
    else:
        prompt = f"""These are search results for: "{query}"

Results:
{raw_text}

Summarize in 2-3 short sentences for voice output.
Speak naturally like a person — no URLs, no bullet points.
Answer directly as Sweety speaking to Boss."""

    try:
        reply = ask_fast([
            {"role": "system", "content": "You are Sweety, a voice assistant. Summarize search results naturally for speaking aloud. Maximum 3 sentences."},
            {"role": "user",   "content": prompt},
        ])
        return reply.strip()
    except Exception as e:
        print(f"Summarize error: {e}")
        return raw_text[:200]


# ─────────────────────────────────────────────
# Layer 3 — AI offline fallback
# ─────────────────────────────────────────────
def offline_answer(query, lang="en"):
    """
    When internet is unavailable — AI answers from its own knowledge.
    """
    if lang == "hi":
        prompt = f"Boss ne poocha: {query}\n\nInternet available nahi hai. Apni knowledge se chhota sa jawab do Hindi mein. Pehle batao ki tum offline ho."
    else:
        prompt = f"Boss asked: {query}\n\nInternet is not available. Answer briefly from your own knowledge. First mention you're offline."

    try:
        reply = ask_fast([
            {"role": "system", "content": "You are Sweety. Internet is offline. Answer from your knowledge briefly."},
            {"role": "user",   "content": prompt},
        ])
        return reply.strip()
    except:
        if lang == "hi":
            return "Boss, abhi internet nahi hai. Baad mein try karo."
        return "Boss, I'm offline right now. Please try again later."


# ─────────────────────────────────────────────
# Check internet connectivity
# ─────────────────────────────────────────────
def is_online():
    try:
        requests.get("https://www.google.com", timeout=3)
        return True
    except:
        return False


# ─────────────────────────────────────────────
# Main search handler
# ─────────────────────────────────────────────
def handle_search(user_text, lang="en"):
    """
    Main entry point — call this from voice_sweety.py.
    Returns voice-friendly answer string or None if not a search query.
    """
    if not is_search_query(user_text):
        return None

    print(f"\nSEARCH | query={user_text} | lang={lang}")

    # Check internet
    if not is_online():
        print("SEARCH | offline — using AI knowledge")
        return offline_answer(user_text, lang)

    # Layer 1 — instant answer
    instant = get_instant_answer(user_text)
    if instant:
        print(f"SEARCH | instant answer found")
        return summarize_results(user_text, instant, lang)

    # Layer 2 — web search
    raw = web_search(user_text)
    if raw:
        print(f"SEARCH | web results found")
        return summarize_results(user_text, raw, lang)

    # Layer 3 — AI fallback
    print("SEARCH | no results — using AI knowledge")
    return offline_answer(user_text, lang)