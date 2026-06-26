# business_partner.py
# ═══════════════════════════════════════════════════════════════════════════════
# BUSINESS PARTNER MODE for Sweety
# Draft emails, schedule meetings, analyze data, research
# ═══════════════════════════════════════════════════════════════════════════════

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass

from brain import ask_smart
from config_v2 import DATA_DIR

@dataclass
class Meeting:
    title: str
    date: str
    time: str
    attendees: List[str]
    description: str = ""
    reminder_set: bool = False

class BusinessPartner:
    """Sweety as a business partner."""

    def __init__(self):
        self.meetings_file = os.path.join(DATA_DIR, "meetings.json")
        self.emails_file = os.path.join(DATA_DIR, "email_drafts.json")
        self.meetings: List[Meeting] = []
        self.email_drafts: List[Dict] = []
        self._load()

    def _load(self):
        try:
            with open(self.meetings_file, "r") as f:
                data = json.load(f)
                self.meetings = [Meeting(**m) for m in data]
        except:
            self.meetings = []

        try:
            with open(self.emails_file, "r") as f:
                self.email_drafts = json.load(f)
        except:
            self.email_drafts = []

    def _save(self):
        with open(self.meetings_file, "w") as f:
            json.dump([m.__dict__ for m in self.meetings], f, indent=2)
        with open(self.emails_file, "w") as f:
            json.dump(self.email_drafts, f, indent=2)

    def draft_email(self, recipient: str, subject: str, context: str, tone: str = "professional") -> str:
        """Draft an email using AI."""
        prompt = f"""Draft a {tone} email.

To: {recipient}
Subject: {subject}
Context: {context}

Write the full email. Keep it concise and professional."""

        try:
            draft = ask_smart([
                {"role": "system", "content": "You are a professional email assistant."},
                {"role": "user", "content": prompt}
            ])

            # Save draft
            self.email_drafts.append({
                "to": recipient,
                "subject": subject,
                "body": draft,
                "created_at": datetime.now().isoformat(),
                "status": "draft"
            })
            self._save()

            return f"Email drafted for {recipient}, Boss.\n\n{draft}"
        except Exception as e:
            return f"Could not draft email: {e}"

    def schedule_meeting(self, title: str, date: str, time: str, 
                        attendees: List[str], description: str = "") -> str:
        """Schedule a meeting."""
        meeting = Meeting(
            title=title,
            date=date,
            time=time,
            attendees=attendees,
            description=description
        )
        self.meetings.append(meeting)
        self._save()

        return f"Meeting '{title}' scheduled for {date} at {time} with {', '.join(attendees)}."

    def list_meetings(self, days: int = 7) -> str:
        """List upcoming meetings."""
        cutoff = datetime.now() + timedelta(days=days)
        upcoming = [
            m for m in self.meetings
            if datetime.strptime(m.date, "%Y-%m-%d") <= cutoff
        ]

        if not upcoming:
            return "No upcoming meetings Boss."

        lines = [f"Upcoming meetings ({len(upcoming)}):"]
        for m in upcoming:
            lines.append(f"  📅 {m.date} {m.time} — {m.title}")
            lines.append(f"     With: {', '.join(m.attendees)}")

        return "\n".join(lines)

    def analyze_text(self, text: str, analysis_type: str = "summary") -> str:
        """Analyze text data."""
        prompts = {
            "summary": f"Summarize this in 3 bullet points:\n\n{text}",
            "sentiment": f"Analyze the sentiment of this text. Is it positive, negative, or neutral?\n\n{text}",
            "action_items": f"Extract action items from this text:\n\n{text}",
            "key_points": f"Extract 5 key points from this text:\n\n{text}"
        }

        prompt = prompts.get(analysis_type, prompts["summary"])

        try:
            result = ask_smart([
                {"role": "system", "content": "You are a business analyst."},
                {"role": "user", "content": prompt}
            ])
            return result
        except Exception as e:
            return f"Analysis failed: {e}"

    def research_topic(self, topic: str, depth: str = "brief") -> str:
        """Research a topic using available knowledge."""
        from search import handle_search

        search_result = handle_search(f"research {topic}", "en")

        if depth == "brief":
            return search_result or f"I found some information about {topic}, Boss."

        # Deep research — ask AI to expand
        prompt = f"""Based on this information about '{topic}':
{search_result}

Provide a detailed analysis covering:
1. Key concepts
2. Current trends
3. Practical applications
4. Recommendations for Boss"""

        try:
            deep_analysis = ask_smart([
                {"role": "system", "content": "You are a research assistant."},
                {"role": "user", "content": prompt}
            ])
            return deep_analysis
        except:
            return search_result or f"Here's what I found about {topic}."

# Global instance
bp = BusinessPartner()

# ── Handlers for voice integration ──

def handle_business_command(user_text: str, lang: str = "en") -> Optional[str]:
    """Parse and handle business partner commands."""
    text_lower = user_text.lower().strip()

    # Draft email
    if any(p in text_lower for p in ["draft email", "write email", "email draft", "email likho"]):
        # Simple extraction — in real use, use AI to parse
        return "Who should I send it to Boss? And what's the subject?"

    # Schedule meeting
    if any(p in text_lower for p in ["schedule meeting", "meeting schedule", "meeting rakh lo"]):
        return "What's the meeting about Boss? Who should attend?"

    # List meetings
    if any(p in text_lower for p in ["my meetings", "upcoming meetings", "meetings dikhao"]):
        return bp.list_meetings()

    # Analyze
    if any(p in text_lower for p in ["analyze this", "summarize this", "key points", "analysis karo"]):
        return "What should I analyze Boss? Read it out or paste it."

    # Research
    if any(p in text_lower for p in ["research", "find out about", "tell me about", "ke baare mein batao"]):
        topic = text_lower.replace("research", "").replace("find out about", "").replace("tell me about", "").strip()
        if topic:
            return bp.research_topic(topic)
        return "What should I research Boss?"

    return None