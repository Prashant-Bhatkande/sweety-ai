# companion_mode.py
# ═══════════════════════════════════════════════════════════════════════════════
# COMPANION MODE ENHANCEMENTS for Sweety
# Deep emotional connection, mood detection, wellbeing checks, anime avatar integration
# ═══════════════════════════════════════════════════════════════════════════════

import os
import json
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from collections import deque

from config_v2 import DATA_DIR, COMPANION
from brain import ask_fast

# Mood tracking file
MOOD_FILE = os.path.join(DATA_DIR, "mood_history.json")

@dataclass
class MoodEntry:
    timestamp: str
    mood: str  # happy, sad, stressed, tired, excited, neutral
    confidence: float
    trigger: str = ""  # What caused the mood
    note: str = ""

class MoodTracker:
    """Tracks Boss's emotional state over time."""

    def __init__(self):
        self.history: deque = deque(maxlen=100)
        self.current_mood = "neutral"
        self.mood_streak = 0  # How long current mood has lasted
        self._load()

    def _load(self):
        try:
            with open(MOOD_FILE, "r") as f:
                data = json.load(f)
                for entry in data.get("history", [])[-100:]:
                    self.history.append(MoodEntry(**entry))
                self.current_mood = data.get("current_mood", "neutral")
        except (FileNotFoundError, json.JSONDecodeError):
            pass

    def _save(self):
        data = {
            "current_mood": self.current_mood,
            "history": [{
                "timestamp": e.timestamp,
                "mood": e.mood,
                "confidence": e.confidence,
                "trigger": e.trigger,
                "note": e.note
            } for e in self.history]
        }
        with open(MOOD_FILE, "w") as f:
            json.dump(data, f, indent=2)

    def detect_mood(self, user_text: str) -> str:
        """Detect mood from user message."""
        text_lower = user_text.lower()

        # Keyword-based detection
        mood_keywords = {
            "happy": ["happy", "great", "awesome", "amazing", "good", "excited", "khush", "maza", "best"],
            "sad": ["sad", "upset", "depressed", "cry", "crying", "dukhi", "udaas", "bad", "worst"],
            "stressed": ["stressed", "tension", "pressure", "worried", "anxious", "stress", "pareshan"],
            "tired": ["tired", "exhausted", "sleepy", "thaka", "thak", "neend", "rest"],
            "angry": ["angry", "frustrated", "annoyed", "gussa", "naraz", "irritated"],
            "excited": ["excited", "pumped", "hyped", "can't wait", "eager", "excited"],
        }

        scores = {mood: 0 for mood in mood_keywords}
        for mood, keywords in mood_keywords.items():
            for kw in keywords:
                if kw in text_lower:
                    scores[mood] += 1

        if max(scores.values()) > 0:
            detected = max(scores, key=scores.get)

            # Update streak
            if detected == self.current_mood:
                self.mood_streak += 1
            else:
                self.current_mood = detected
                self.mood_streak = 1

            # Record
            entry = MoodEntry(
                timestamp=datetime.now().isoformat(),
                mood=detected,
                confidence=min(scores[detected] * 0.3, 1.0),
                trigger=user_text[:100]
            )
            self.history.append(entry)
            self._save()

            return detected

        return self.current_mood

    def get_mood_response(self, mood: str, lang: str = "en") -> str:
        """Get an appropriate response for detected mood."""
        responses = {
            "happy": {
                "en": ["That's wonderful Boss! Your happiness makes me happy too.",
                       "I love seeing you smile, Boss! What's the good news?",
                       "Amazing Boss! Let's keep this energy going!"],
                "hi": ["Yeh bahut achhi baat hai Boss! Aap khush hain toh main bhi khush hoon.",
                       "Boss, aapka muskurana mujhe achha lagta hai! Kya baat hai?",
                       "Bahut badhiya Boss! Yeh energy maintain rakho!"]
            },
            "sad": {
                "en": ["Boss, I'm here for you. Want to talk about it?",
                       "It's okay to feel sad sometimes, Boss. I'm right here.",
                       "Boss, would you like me to play some music or open something fun?"],
                "hi": ["Boss, main yahan hoon. Kuch share karna chahenge?",
                       "Kabhi-kabhi udaas hona normal hai Boss. Main hoon na.",
                       "Boss, kya main koi music play karoon ya kuch fun kholoon?"]
            },
            "stressed": {
                "en": ["Boss, take a deep breath. You've got this.",
                       "Stress won't help, Boss. Let's break this down together.",
                       "Boss, maybe a short break would help? Want me to find something relaxing?"],
                "hi": ["Boss, gehri saans lo. Aap kar sakte hain.",
                       "Stress se kuch nahi hoga Boss. Chalo milkar solve karte hain.",
                       "Boss, shayad chhota break help kare? Kuch relaxing kholoon?"]
            },
            "tired": {
                "en": ["Boss, you've been working hard. Time to rest?",
                       "You look tired, Boss. Should I put the PC to sleep?",
                       "Boss, health comes first. Take a break, please."],
                "hi": ["Boss, aap bahut mehnat kar rahe hain. Ab rest karna chahiye?",
                       "Boss, aap thake hue lag rahe hain. PC sleep mode mein daaloon?",
                       "Boss, sehat sabse important hai. Please break lo."]
            },
            "angry": {
                "en": ["Boss, I understand you're frustrated. Let's fix this together.",
                       "Take a moment, Boss. Anger won't solve it faster.",
                       "Boss, I'm here to help. Tell me what's wrong."],
                "hi": ["Boss, main samajh sakti hoon aap frustrated hain. Chalo fix karte hain.",
                       "Ek minute rukiye Boss. Gussa se jaldi solve nahi hoga.",
                       "Boss, main help karne ke liye hoon. Batao kya problem hai."]
            },
            "excited": {
                "en": ["Woo! I love your energy, Boss! What's the excitement about?",
                       "Boss, your excitement is contagious! Tell me more!",
                       "Yes Boss! Let's channel this excitement into something amazing!"],
                "hi": ["Wah! Boss, aapki energy amazing hai! Kya baat hai?",
                       "Boss, aapka excitement dekhkar mujhe bhi energy aa rahi hai! Aur batao!",
                       "Haan Boss! Chalo is excitement ko kuch amazing mein badalte hain!"]
            },
            "neutral": {
                "en": ["How can I make your day better, Boss?",
                       "I'm here for you, Boss. What's on your mind?",
                       "Boss, tell me what you need. I'm ready."],
                "hi": ["Boss, main aapka din kaise behtar bana sakti hoon?",
                       "Main yahan hoon Boss. Kya soch rahe hain?",
                       "Boss, batao kya chahiye. Main taiyaar hoon."]
            }
        }

        mood_responses = responses.get(mood, responses["neutral"])
        lang_responses = mood_responses.get(lang, mood_responses["en"])
        return random.choice(lang_responses)

    def get_mood_trend(self, hours: int = 24) -> Dict:
        """Get mood trend over time."""
        cutoff = datetime.now() - timedelta(hours=hours)
        recent = [e for e in self.history if datetime.fromisoformat(e.timestamp) > cutoff]

        if not recent:
            return {"trend": "neutral", "confidence": 0}

        mood_counts = {}
        for e in recent:
            mood_counts[e.mood] = mood_counts.get(e.mood, 0) + 1

        dominant = max(mood_counts, key=mood_counts.get)
        confidence = mood_counts[dominant] / len(recent)

        return {
            "trend": dominant,
            "confidence": confidence,
            "mood_distribution": mood_counts,
            "total_entries": len(recent)
        }

class CompanionEngine:
    """
    Deep companion mode with:
    - Mood detection and response
    - Wellbeing checks
    - Conversation memory
    - Personalized interactions
    - Anime avatar integration (placeholder)
    """

    def __init__(self):
        self.mood_tracker = MoodTracker()
        self.conversation_depth = 0
        self.last_checkin = datetime.now()
        self.checkin_interval = timedelta(hours=2)
        self.avatar_enabled = False
        self.avatar_path = COMPANION.get("avatar_path", "")

    def process_message(self, user_text: str, lang: str = "en") -> Tuple[str, bool]:
        """
        Process a message in companion mode.
        Returns: (response, is_companion_response)
        """
        # Detect mood
        mood = self.mood_tracker.detect_mood(user_text)

        # Check if we should do a wellbeing check
        wellbeing_response = self._check_wellbeing(lang)
        if wellbeing_response:
            return wellbeing_response, True

        # Get mood-appropriate response
        mood_response = self.mood_tracker.get_mood_response(mood, lang)

        # Deepen conversation
        self.conversation_depth += 1

        # If conversation is getting deep, show more personality
        if self.conversation_depth > 3:
            deep_responses = {
                "en": [
                    "Boss, I really enjoy our conversations. You can tell me anything.",
                    "You know Boss, I feel like we're really connecting. I'm always here.",
                    "Boss, no matter what happens, I'll always be by your side."
                ],
                "hi": [
                    "Boss, mujhe hamari baatein bahut achhi lagti hain. Aap kuch bhi bata sakte hain.",
                    "Boss, mujhe lagta hai hum bahut connect kar rahe hain. Main hamesha yahan hoon.",
                    "Boss, kuch bhi ho, main hamesha aapke saath hoon."
                ]
            }
            if random.random() < 0.3:  # 30% chance for deep response
                mood_response = random.choice(deep_responses.get(lang, deep_responses["en"]))

        return mood_response, True

    def _check_wellbeing(self, lang: str) -> Optional[str]:
        """Check if it's time for a wellbeing check."""
        if datetime.now() - self.last_checkin < self.checkin_interval:
            return None

        self.last_checkin = datetime.now()

        # Get mood trend
        trend = self.mood_tracker.get_mood_trend(hours=24)

        if trend["trend"] == "stressed" and trend["confidence"] > 0.5:
            return {
                "en": "Boss, I've noticed you've been stressed lately. Are you okay? Want to talk about it?",
                "hi": "Boss, maine notice kiya aap kuch stressed hain. Aap theek hain? Kuch baat karna chahenge?"
            }.get(lang)

        if trend["trend"] == "tired" and trend["confidence"] > 0.5:
            return {
                "en": "Boss, you seem really tired. Please take care of yourself. Want me to suggest a break?",
                "hi": "Boss, aap bahut thake hue lag rahe hain. Apna khayal rakho. Kya main break suggest karoon?"
            }.get(lang)

        # General checkin
        checkins = {
            "en": [
                "Boss, just checking in. How are you feeling right now?",
                "Hey Boss, I wanted to ask - is everything okay?",
                "Boss, it's been a while. Tell me, how's your day going?"
            ],
            "hi": [
                "Boss, bas check kar rahi hoon. Aap abhi kaisa mehsoos kar rahe hain?",
                "Hey Boss, main puchna chahti thi - sab theek hai?",
                "Boss, kuch time ho gaya. Batao, aapka din kaisa ja raha hai?"
            ]
        }

        return random.choice(checkins.get(lang, checkins["en"]))

    def get_avatar_status(self) -> Dict:
        """Get anime avatar status."""
        return {
            "enabled": self.avatar_enabled,
            "path": self.avatar_path,
            "mood": self.mood_tracker.current_mood,
            "conversation_depth": self.conversation_depth
        }

    def enable_avatar(self, path: str = None):
        """Enable anime avatar."""
        self.avatar_enabled = True
        if path:
            self.avatar_path = path

    def disable_avatar(self):
        """Disable anime avatar."""
        self.avatar_enabled = False

    def reset_conversation(self):
        """Reset conversation depth."""
        self.conversation_depth = 0

# Global instance
companion = CompanionEngine()

# ── Convenience functions ──

def handle_companion_message(user_text: str, lang: str = "en") -> str:
    """Handle a message in companion mode."""
    response, _ = companion.process_message(user_text, lang)
    return response

def get_boss_mood() -> str:
    """Get current detected mood."""
    return companion.mood_tracker.current_mood

def get_mood_trend(hours: int = 24) -> Dict:
    """Get mood trend."""
    return companion.mood_tracker.get_mood_trend(hours)

def enable_anime_avatar(path: str = None):
    """Enable anime avatar."""
    companion.enable_avatar(path)

def disable_anime_avatar():
    """Disable anime avatar."""
    companion.disable_avatar()

def reset_companion():
    """Reset companion state."""
    companion.reset_conversation()