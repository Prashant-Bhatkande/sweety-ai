# smart_memory.py
# ═══════════════════════════════════════════════════════════════════════════════
# Smart Memory for Sweety — Remembers conversations, habits, and context
# ═══════════════════════════════════════════════════════════════════════════════

import os
import json
import time
from datetime import datetime, timedelta

# ── Config ──
MEMORY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memory_data")
CONVERSATION_FILE = os.path.join(MEMORY_DIR, "conversations.json")
HABITS_FILE = os.path.join(MEMORY_DIR, "habits.json")
REMINDERS_FILE = os.path.join(MEMORY_DIR, "reminders.json")
KNOWLEDGE_FILE = os.path.join(MEMORY_DIR, "knowledge.json")

os.makedirs(MEMORY_DIR, exist_ok=True)

# ── Helper functions ──
def load_json(path, default=None):
    if default is None:
        default = {}
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return default

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# ═══════════════════════════════════════════════════════════════════════════════
# CONVERSATION MEMORY
# ═══════════════════════════════════════════════════════════════════════════════

def save_conversation(user_text, sweety_reply, topic=""):
    """Save a conversation exchange for long-term memory."""
    conversations = load_json(CONVERSATION_FILE, {"conversations": []})

    entry = {
        "timestamp": datetime.now().isoformat(),
        "user": user_text,
        "sweety": sweety_reply,
        "topic": topic
    }

    conversations["conversations"].append(entry)

    # Keep only last 100 conversations
    conversations["conversations"] = conversations["conversations"][-100:]

    save_json(CONVERSATION_FILE, conversations)

def get_recent_conversations(hours=24, limit=5):
    """Get conversations from the last N hours."""
    conversations = load_json(CONVERSATION_FILE, {"conversations": []})
    cutoff = datetime.now() - timedelta(hours=hours)

    recent = []
    for conv in reversed(conversations["conversations"]):
        conv_time = datetime.fromisoformat(conv["timestamp"])
        if conv_time > cutoff:
            recent.append(conv)
        if len(recent) >= limit:
            break

    return recent

def get_conversation_summary(hours=24):
    """Get a summary of recent conversations."""
    recent = get_recent_conversations(hours)
    if not recent:
        return "No recent conversations."

    topics = []
    for conv in recent:
        if conv["topic"] and conv["topic"] not in topics:
            topics.append(conv["topic"])

    if topics:
        return f"We talked about: {', '.join(topics)}."
    return f"We had {len(recent)} conversations recently."

def search_conversations(keyword):
    """Search past conversations for a keyword."""
    conversations = load_json(CONVERSATION_FILE, {"conversations": []})
    matches = []

    for conv in conversations["conversations"]:
        if keyword.lower() in conv["user"].lower() or keyword.lower() in conv["sweety"].lower():
            matches.append(conv)

    return matches[-5:]  # Return last 5 matches

# ═══════════════════════════════════════════════════════════════════════════════
# HABITS & ROUTINES
# ═══════════════════════════════════════════════════════════════════════════════

def record_activity(activity_type):
    """Record that Boss did something (e.g., 'coding', 'gaming', 'meeting')."""
    habits = load_json(HABITS_FILE, {"activities": {}})

    today = datetime.now().strftime("%Y-%m-%d")

    if today not in habits["activities"]:
        habits["activities"][today] = []

    habits["activities"][today].append({
        "time": datetime.now().strftime("%H:%M"),
        "activity": activity_type
    })

    save_json(HABITS_FILE, habits)

def get_today_activities():
    """Get what Boss did today."""
    habits = load_json(HABITS_FILE, {"activities": {}})
    today = datetime.now().strftime("%Y-%m-%d")
    return habits["activities"].get(today, [])

def get_activity_summary(days=7):
    """Get activity summary for last N days."""
    habits = load_json(HABITS_FILE, {"activities": {}})

    summary = {}
    for date, activities in list(habits["activities"].items())[-days:]:
        for act in activities:
            activity = act["activity"]
            summary[activity] = summary.get(activity, 0) + 1

    return summary

# ═══════════════════════════════════════════════════════════════════════════════
# REMINDERS
# ═══════════════════════════════════════════════════════════════════════════════

def add_reminder(text, due_time=None):
    """Add a reminder for Boss."""
    reminders = load_json(REMINDERS_FILE, {"reminders": []})

    if due_time is None:
        due_time = (datetime.now() + timedelta(hours=1)).isoformat()

    reminder = {
        "id": int(time.time()),
        "text": text,
        "created": datetime.now().isoformat(),
        "due": due_time,
        "done": False
    }

    reminders["reminders"].append(reminder)
    save_json(REMINDERS_FILE, reminders)
    return reminder["id"]

def get_pending_reminders():
    reminders = load_json(
        REMINDERS_FILE,
        {"reminders": []}
    )

    pending = []

    for rem in reminders["reminders"]:
        if not rem.get("done", False):
            pending.append(rem)

    return pending

    for rem in reminders["reminders"]:
        if not rem.get("done", False):
            due = datetime.fromisoformat(rem["due"])
            if due > now:
                pending.append(rem)

    return pending

def get_overdue_reminders():
    """Get reminders that are past due."""
    reminders = load_json(REMINDERS_FILE, {"reminders": []})
    now = datetime.now()

    overdue = []
    for rem in reminders["reminders"]:
        if not rem["done"]:
            due = datetime.fromisoformat(rem["due"])
            if due <= now:
                overdue.append(rem)

    return overdue

def mark_reminder_done(reminder_id):
    """Mark a reminder as done."""
    reminders = load_json(REMINDERS_FILE, {"reminders": []})

    for rem in reminders["reminders"]:
        if rem["id"] == reminder_id:
            rem["done"] = True
            save_json(REMINDERS_FILE, reminders)
            return True

    return False

# ═══════════════════════════════════════════════════════════════════════════════
# KNOWLEDGE BASE
# ═══════════════════════════════════════════════════════════════════════════════

def learn_fact(topic, fact):
    """Teach Sweety a fact about something."""
    knowledge = load_json(KNOWLEDGE_FILE, {"facts": {}})

    if topic not in knowledge["facts"]:
        knowledge["facts"][topic] = []

    knowledge["facts"][topic].append({
        "fact": fact,
        "learned": datetime.now().isoformat()
    })

    save_json(KNOWLEDGE_FILE, knowledge)

def recall_fact(topic):
    """Recall what Sweety knows about a topic."""
    knowledge = load_json(KNOWLEDGE_FILE, {"facts": {}})

    facts = knowledge["facts"].get(topic, [])
    if facts:
        return facts[-1]["fact"]  # Return most recent fact
    return None

def search_knowledge(keyword):
    """Search knowledge base for a keyword."""
    knowledge = load_json(KNOWLEDGE_FILE, {"facts": {}})

    matches = []
    for topic, facts in knowledge["facts"].items():
        if keyword.lower() in topic.lower():
            matches.extend(facts)
        else:
            for fact in facts:
                if keyword.lower() in fact["fact"].lower():
                    matches.append(fact)

    return matches

def get_preference(key):
    """Helper fallback to read custom settings via recall_fact."""
    return recall_fact(key)

# ═══════════════════════════════════════════════════════════════════════════════
# SMART MEMORY HANDLER (for voice_sweety.py)
# ═══════════════════════════════════════════════════════════════════════════════

def handle_smart_memory(user_text, lang="en"):
    """Handle smart memory commands. Returns response or None."""
    text_lower = user_text.lower()

    # ── Recall recent conversations ──
    if any(p in text_lower for p in ["what did we talk about", "what were we discussing", "remember we talked about", "kya baat kar rahe the"]):
        summary = get_conversation_summary(hours=24)
        return f"{summary} Boss."

    # ── Search past conversations ──
    if text_lower.startswith("remember when") or text_lower.startswith("do you remember"):
        # Extract keyword
        keyword = text_lower.replace("remember when", "").replace("do you remember", "").replace("when i", "").strip()
        if keyword:
            matches = search_conversations(keyword)
            if matches:
                last_match = matches[-1]
                return f"Yes Boss, you asked about '{last_match['user']}' and I said '{last_match['sweety']}'."
            return f"I don't remember us talking about {keyword}, Boss."

    # ── Today's activities ──
    if any(p in text_lower for p in ["what did i do today", "what have i been doing", "mera din kaisa raha"]):
        activities = get_today_activities()
        if activities:
            acts = ", ".join([a["activity"] for a in activities[-5:]])
            return f"Today you did: {acts}, Boss."
        return "I don't have any activities recorded for today, Boss."

    # ── Check reminders ──
    if any(p in text_lower for p in ["what are my reminders", "do i have any reminders", "kya yaad dilana hai"]):
        pending = get_pending_reminders()

        if pending:
            rem_text = "\n".join([f"- {r['text']}" for r in pending])
            return "You have reminders:\n" + rem_text + "\nBoss."

        return "No reminders, Boss."

    # ── Check overdue reminders ──
    if any(p in text_lower for p in ["did i miss anything", "overdue reminders", "kya reh gaya"]):
        overdue = get_overdue_reminders()
        if overdue:
            rem_text = ", ".join([r["text"] for r in overdue[:3]])
            return f"You missed: {rem_text}, Boss."
        return "Nothing overdue, Boss."
        
    # ── Ask what Sweety remembers ──
    if any(p in text_lower for p in ["what do you know about me", "what do you remember about me", "tell me about me"]):
        remembered = []

        for key in ["favorite_color", "favorite_food", "favorite_game", "name"]:
            value = get_preference(key)
            if value:
                remembered.append(f"{key.replace('_',' ')}: {value}")

        if remembered:
            return "Boss, I remember:\n" + "\n".join([f"- {x}" for x in remembered])

        return "I don't know much about you yet Boss."

    # ── Recall learned facts ──
    if text_lower.startswith("what do you know about") or text_lower.startswith("tell me about"):
        topic = text_lower.replace("what do you know about", "").replace("tell me about", "").strip()
        fact = recall_fact(topic)
        if fact:
            return f"I know that {topic} is {fact}, Boss."
        return f"I don't know much about {topic} yet, Boss."

    return None

# ── Convenience function for voice_sweety.py ──
def save_interaction(user_text, sweety_reply, topic=""):
    """Save an interaction to long-term memory."""
    save_conversation(user_text, sweety_reply, topic)