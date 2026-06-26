# semantic_memory.py
# ═══════════════════════════════════════════════════════════════════════════════
# LONG-TERM SEMANTIC MEMORY for Sweety
# Remembers conversations, learns habits, builds user profile over time
# ═══════════════════════════════════════════════════════════════════════════════

import os
import json
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict

from config_v2 import DATA_DIR
from brain import ask_fast

MEMORY_DB_FILE = os.path.join(DATA_DIR, "semantic_memory.json")

@dataclass
class MemoryEntry:
    timestamp: str
    category: str  # conversation, fact, event, preference, habit, emotion
    content: str
    importance: float  # 0.0 to 1.0
    context: str = ""  # surrounding context
    tags: List[str] = None
    access_count: int = 0
    last_accessed: str = ""

    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if not self.last_accessed:
            self.last_accessed = self.timestamp

class SemanticMemory:
    """
    Advanced memory system that:
    - Stores conversations with context
    - Extracts facts automatically
    - Learns user habits and preferences
    - Retrieves relevant memories by semantic similarity
    - Builds a comprehensive user profile
    """

    def __init__(self):
        self.db_file = MEMORY_DB_FILE
        self.entries: List[MemoryEntry] = []
        self.user_profile: Dict = {}
        self.habits: Dict = defaultdict(int)
        self._load()

    def _load(self):
        """Load memory database from disk."""
        try:
            with open(self.db_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.entries = [MemoryEntry(**e) for e in data.get("entries", [])]
                self.user_profile = data.get("profile", {})
                self.habits = defaultdict(int, data.get("habits", {}))
        except (FileNotFoundError, json.JSONDecodeError):
            self.entries = []
            self.user_profile = {
                "name": "Boss",
                "preferred_language": "en",
                "communication_style": "casual",
                "common_topics": [],
                "work_hours": {"start": 9, "end": 18},
                "stress_level": "normal",
                "first_interaction": datetime.now().isoformat(),
            }

    def _save(self):
        """Save memory database to disk."""
        data = {
            "entries": [asdict(e) for e in self.entries],
            "profile": self.user_profile,
            "habits": dict(self.habits),
            "last_updated": datetime.now().isoformat()
        }
        os.makedirs(os.path.dirname(self.db_file), exist_ok=True)
        with open(self.db_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def add_conversation(self, user_msg: str, assistant_msg: str, 
                         context: str = "", importance: float = 0.5):
        """Store a conversation exchange."""
        entry = MemoryEntry(
            timestamp=datetime.now().isoformat(),
            category="conversation",
            content=f"Boss: {user_msg} | Sweety: {assistant_msg}",
            importance=importance,
            context=context,
            tags=self._extract_tags(user_msg + " " + assistant_msg)
        )
        self.entries.append(entry)

        # Auto-extract facts
        self._auto_extract_facts(user_msg, assistant_msg)

        # Update habits
        self._update_habits(user_msg)

        self._save()

    def add_fact(self, content: str, category: str = "fact", 
                 importance: float = 0.7, tags: List[str] = None):
        """Add a learned fact about Boss."""
        entry = MemoryEntry(
            timestamp=datetime.now().isoformat(),
            category=category,
            content=content,
            importance=importance,
            tags=tags or []
        )
        self.entries.append(entry)
        self._save()

    def add_event(self, description: str, importance: float = 0.6):
        """Record an event."""
        entry = MemoryEntry(
            timestamp=datetime.now().isoformat(),
            category="event",
            content=description,
            importance=importance
        )
        self.entries.append(entry)
        self._save()

    def retrieve_relevant(self, query: str, max_results: int = 5) -> List[MemoryEntry]:
        """Find memories relevant to current query using keyword matching."""
        query_words = set(query.lower().split())
        scored = []

        for entry in self.entries:
            entry_words = set(entry.content.lower().split())
            tag_words = set(" ".join(entry.tags).lower().split())

            # Score based on word overlap
            content_score = len(query_words & entry_words)
            tag_score = len(query_words & tag_words) * 2  # Tags weighted more

            # Boost recent and important memories
            age_days = (datetime.now() - datetime.fromisoformat(entry.timestamp)).days
            recency_boost = max(0, 1 - (age_days / 30))  # Decay over 30 days
            importance_boost = entry.importance

            total_score = (content_score + tag_score) * (1 + recency_boost + importance_boost)

            if total_score > 0:
                scored.append((total_score, entry))
                entry.access_count += 1
                entry.last_accessed = datetime.now().isoformat()

        scored.sort(key=lambda x: x[0], reverse=True)
        return [entry for _, entry in scored[:max_results]]

    def get_user_profile_summary(self) -> str:
        """Generate a summary of what we know about Boss."""
        profile = self.user_profile
        facts = [e for e in self.entries if e.category == "fact"]
        recent_facts = sorted(facts, key=lambda x: x.timestamp, reverse=True)[:10]

        lines = ["## What I know about Boss"]

        if profile.get("name"):
            lines.append(f"- Name: {profile['name']}")
        if profile.get("preferred_language"):
            lines.append(f"- Preferred language: {profile['preferred_language']}")
        if profile.get("communication_style"):
            lines.append(f"- Communication style: {profile['communication_style']}")

        if recent_facts:
            lines.append("\n## Recent facts learned")
            for fact in recent_facts:
                lines.append(f"- {fact.content}")

        # Top habits
        top_habits = sorted(self.habits.items(), key=lambda x: x[1], reverse=True)[:5]
        if top_habits:
            lines.append("\n## Common habits")
            for habit, count in top_habits:
                lines.append(f"- {habit}: {count} times")

        return "\n".join(lines)

    def get_context_for_prompt(self, current_query: str) -> str:
        """Get relevant context to inject into AI prompt."""
        relevant = self.retrieve_relevant(current_query, max_results=3)

        if not relevant:
            return ""

        context_lines = ["\n## Relevant memories"]
        for entry in relevant:
            if entry.category == "conversation":
                context_lines.append(f"- Previous conversation: {entry.content[:200]}")
            else:
                context_lines.append(f"- {entry.content[:200]}")

        return "\n".join(context_lines)

    def _auto_extract_facts(self, user_msg: str, assistant_msg: str):
        """Use AI to extract facts from conversation."""
        # Only extract for significant messages
        if len(user_msg) < 10:
            return

        prompt = f"""Extract key facts about the user from this conversation.
Return ONLY a JSON array of short strings. No explanation.

User: {user_msg}
Assistant: {assistant_msg}

Facts:"""

        try:
            raw = ask_fast([
                {"role": "system", "content": "Extract facts about user. Return JSON array only."},
                {"role": "user", "content": prompt}
            ], max_tokens=150)

            raw = raw.strip()
            if "```" in raw:
                raw = raw.split("```")[1].replace("json", "").strip()

            facts = json.loads(raw)
            if isinstance(facts, list):
                for fact in facts:
                    if isinstance(fact, str) and len(fact) > 5:
                        self.add_fact(fact, category="auto_extracted", importance=0.6)
        except:
            pass  # Silent fail for auto-extraction

    def _extract_tags(self, text: str) -> List[str]:
        """Extract simple tags from text."""
        # Common topics to tag
        topics = {
            "coding": ["code", "python", "programming", "project", "vscode", "developer"],
            "work": ["work", "job", "office", "meeting", "deadline", "boss"],
            "personal": ["family", "friend", "home", "love", "feel"],
            "tech": ["computer", "phone", "app", "software", "hardware"],
            "health": ["tired", "sleep", "eat", "food", "exercise", "sick"],
            "entertainment": ["movie", "game", "music", "youtube", "video"],
        }

        text_lower = text.lower()
        tags = []
        for category, keywords in topics.items():
            if any(kw in text_lower for kw in keywords):
                tags.append(category)

        return tags

    def _update_habits(self, user_msg: str):
        """Track user habits from messages."""
        text_lower = user_msg.lower()

        # Track time-based habits
        hour = datetime.now().hour
        if 6 <= hour < 12:
            self.habits["morning_active"] += 1
        elif 12 <= hour < 18:
            self.habits["afternoon_active"] += 1
        else:
            self.habits["evening_active"] += 1

        # Track topic habits
        if any(w in text_lower for w in ["code", "program", "project", "python"]):
            self.habits["coding"] += 1
        if any(w in text_lower for w in ["youtube", "video", "movie", "music"]):
            self.habits["entertainment"] += 1
        if any(w in text_lower for w in ["tired", "sleep", "rest"]):
            self.habits["tired"] += 1

    def get_stats(self) -> Dict:
        """Get memory statistics."""
        return {
            "total_entries": len(self.entries),
            "conversations": len([e for e in self.entries if e.category == "conversation"]),
            "facts": len([e for e in self.entries if e.category == "fact"]),
            "events": len([e for e in self.entries if e.category == "event"]),
            "habits": dict(self.habits),
            "profile": self.user_profile
        }

# Global instance
semantic_memory = SemanticMemory()

# ── Convenience functions for voice_sweety.py integration ──

def remember_conversation(user_msg: str, assistant_msg: str, context: str = ""):
    """Remember a conversation exchange."""
    semantic_memory.add_conversation(user_msg, assistant_msg, context)

def get_memory_context(query: str) -> str:
    """Get relevant memory context for a query."""
    return semantic_memory.get_context_for_prompt(query)

def get_boss_profile() -> str:
    """Get what we know about Boss."""
    return semantic_memory.get_user_profile_summary()

def add_memory_fact(fact: str, category: str = "fact"):
    """Add a fact to memory."""
    semantic_memory.add_fact(fact, category=category)

def get_memory_stats() -> Dict:
    """Get memory statistics."""
    return semantic_memory.get_stats()