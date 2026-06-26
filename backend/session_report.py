# session_report.py
# ═══════════════════════════════════════════════════════════════════════════════
# SESSION REPORT GENERATOR for Sweety
# Creates detailed progress reports as per project specification
# ═══════════════════════════════════════════════════════════════════════════════

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from pathlib import Path

from config_v2 import BASE_DIR, DATA_DIR

REPORTS_DIR = os.path.join(DATA_DIR, "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

@dataclass
class SessionEvent:
    timestamp: str
    event_type: str  # command, error, tool_use, conversation, mode_change
    description: str
    details: Dict = field(default_factory=dict)
    success: bool = True

class SessionTracker:
    """
    Tracks everything that happens in a Sweety session.
    Generates detailed progress reports at the end.
    """

    def __init__(self):
        self.session_start = datetime.now()
        self.events: List[SessionEvent] = []
        self.files_created: List[str] = []
        self.files_modified: List[str] = []
        self.files_deleted: List[str] = []
        self.features_added: List[str] = []
        self.bugs_fixed: List[str] = []
        self.decisions_made: List[str] = []
        self.commands_executed: int = 0
        self.errors_encountered: int = 0
        self.ai_calls: int = 0
        self.tools_used: Dict[str, int] = {}
        self.languages_used: Dict[str, int] = {"en": 0, "hi": 0}
        self.current_mode = "normal"
        self.session_id = self._generate_session_id()

    def _generate_session_id(self) -> str:
        """Generate unique session ID."""
        return f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    def log_event(self, event_type: str, description: str, 
                  details: Dict = None, success: bool = True):
        """Log a session event."""
        event = SessionEvent(
            timestamp=datetime.now().isoformat(),
            event_type=event_type,
            description=description,
            details=details or {},
            success=success
        )
        self.events.append(event)

        # Update counters
        if event_type == "command":
            self.commands_executed += 1
        elif event_type == "error":
            self.errors_encountered += 1
        elif event_type == "ai_call":
            self.ai_calls += 1
        elif event_type == "tool_use":
            tool_name = details.get("tool", "unknown") if details else "unknown"
            self.tools_used[tool_name] = self.tools_used.get(tool_name, 0) + 1
        elif event_type == "language":
            lang = details.get("language", "en") if details else "en"
            self.languages_used[lang] = self.languages_used.get(lang, 0) + 1

    def log_file_created(self, filepath: str):
        """Log a file creation."""
        self.files_created.append(filepath)
        self.log_event("file", f"Created: {filepath}")

    def log_file_modified(self, filepath: str):
        """Log a file modification."""
        self.files_modified.append(filepath)
        self.log_event("file", f"Modified: {filepath}")

    def log_file_deleted(self, filepath: str):
        """Log a file deletion."""
        self.files_deleted.append(filepath)
        self.log_event("file", f"Deleted: {filepath}")

    def log_feature_added(self, feature: str):
        """Log a feature addition."""
        self.features_added.append(feature)
        self.log_event("feature", f"Added: {feature}")

    def log_bug_fixed(self, bug: str):
        """Log a bug fix."""
        self.bugs_fixed.append(bug)
        self.log_event("bugfix", f"Fixed: {bug}")

    def log_decision(self, decision: str):
        """Log a decision."""
        self.decisions_made.append(decision)
        self.log_event("decision", f"Decision: {decision}")

    def set_mode(self, mode: str):
        """Set current mode."""
        self.current_mode = mode
        self.log_event("mode_change", f"Switched to {mode} mode")

    def generate_report(self) -> str:
        """Generate detailed session report."""
        duration = datetime.now() - self.session_start
        duration_str = str(duration).split(".")[0]  # Remove microseconds

        report_lines = [
            "=" * 70,
            "                    SWEETY SESSION REPORT",
            "=" * 70,
            "",
            f"Session ID:        {self.session_id}",
            f"Session Start:     {self.session_start.strftime('%Y-%m-%d %H:%M:%S')}",
            f"Session End:       {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Duration:          {duration_str}",
            f"Current Mode:      {self.current_mode}",
            "",
            "-" * 70,
            "                         STATISTICS",
            "-" * 70,
            "",
            f"Commands Executed:     {self.commands_executed}",
            f"AI Calls Made:         {self.ai_calls}",
            f"Errors Encountered:    {self.errors_encountered}",
            f"Success Rate:          {(self.commands_executed - self.errors_encountered) / max(self.commands_executed, 1) * 100:.1f}%",
            "",
            "Language Usage:",
        ]

        for lang, count in self.languages_used.items():
            if count > 0:
                report_lines.append(f"  {lang.upper()}: {count} interactions")

        report_lines.extend([
            "",
            "Tools Used:",
        ])

        if self.tools_used:
            for tool, count in sorted(self.tools_used.items(), key=lambda x: x[1], reverse=True):
                report_lines.append(f"  {tool}: {count} times")
        else:
            report_lines.append("  No tools used in this session")

        report_lines.extend([
            "",
            "-" * 70,
            "                      FILES CHANGED",
            "-" * 70,
            "",
        ])

        if self.files_created:
            report_lines.append("Files Created:")
            for f in self.files_created:
                report_lines.append(f"  + {f}")
            report_lines.append("")

        if self.files_modified:
            report_lines.append("Files Modified:")
            for f in self.files_modified:
                report_lines.append(f"  ~ {f}")
            report_lines.append("")

        if self.files_deleted:
            report_lines.append("Files Deleted:")
            for f in self.files_deleted:
                report_lines.append(f"  - {f}")
            report_lines.append("")

        report_lines.extend([
            "-" * 70,
            "                      FEATURES & FIXES",
            "-" * 70,
            "",
        ])

        if self.features_added:
            report_lines.append("Features Added:")
            for f in self.features_added:
                report_lines.append(f"  ✓ {f}")
            report_lines.append("")

        if self.bugs_fixed:
            report_lines.append("Bugs Fixed:")
            for b in self.bugs_fixed:
                report_lines.append(f"  🐛 {b}")
            report_lines.append("")

        if self.decisions_made:
            report_lines.append("Decisions Made:")
            for d in self.decisions_made:
                report_lines.append(f"  💡 {d}")
            report_lines.append("")

        report_lines.extend([
            "-" * 70,
            "                      EVENT TIMELINE",
            "-" * 70,
            "",
        ])

        # Show last 20 events
        for event in self.events[-20:]:
            time_str = datetime.fromisoformat(event.timestamp).strftime("%H:%M:%S")
            status = "✓" if event.success else "✗"
            report_lines.append(f"  [{time_str}] {status} {event.event_type}: {event.description}")

        report_lines.extend([
            "",
            "-" * 70,
            "                       CURRENT STATUS",
            "-" * 70,
            "",
            f"Mode:              {self.current_mode}",
            f"Total Events:      {len(self.events)}",
            f"Session Active:    {'Yes' if duration < timedelta(hours=1) else 'No (ended)'}",
            "",
            "-" * 70,
            "                        NEXT TASKS",
            "-" * 70,
            "",
            "1. Test all new features thoroughly",
            "2. Fix any reported bugs",
            "3. Add Groq/Google AI fallback (if API keys available)",
            "4. Build Android companion app",
            "5. Integrate anime avatar for companion mode",
            "6. Add long-term memory persistence",
            "7. Implement business partner analytics",
            "",
            "=" * 70,
            "              Report saved. Session data preserved.",
            "=" * 70,
        ])

        return "".join(report_lines)

    def save_report(self) -> str:
        """Save report to file and return path."""
        report = self.generate_report()
        filename = f"report_{self.session_id}.txt"
        filepath = os.path.join(REPORTS_DIR, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report)

        # Also save JSON for programmatic access
        json_path = os.path.join(REPORTS_DIR, f"{self.session_id}.json")
        session_data = {
            "session_id": self.session_id,
            "start_time": self.session_start.isoformat(),
            "end_time": datetime.now().isoformat(),
            "statistics": {
                "commands": self.commands_executed,
                "errors": self.errors_encountered,
                "ai_calls": self.ai_calls,
                "tools_used": self.tools_used,
                "languages": self.languages_used
            },
            "files": {
                "created": self.files_created,
                "modified": self.files_modified,
                "deleted": self.files_deleted
            },
            "features": self.features_added,
            "bugs_fixed": self.bugs_fixed,
            "decisions": self.decisions_made,
            "events": [
                {
                    "timestamp": e.timestamp,
                    "type": e.event_type,
                    "description": e.description,
                    "success": e.success
                }
                for e in self.events
            ]
        }

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False)

        return filepath

    def get_summary(self) -> str:
        """Get a brief summary of the session."""
        duration = datetime.now() - self.session_start
        return f"""
Session Summary:
- Duration: {str(duration).split(".")[0]}
- Commands: {self.commands_executed}
- Errors: {self.errors_encountered}
- AI Calls: {self.ai_calls}
- Features Added: {len(self.features_added)}
- Bugs Fixed: {len(self.bugs_fixed)}
"""

# Global instance
session_tracker = SessionTracker()

# ── Convenience functions ──

def log_command(command: str, success: bool = True):
    """Log a command execution."""
    session_tracker.log_event("command", command, success=success)

def log_error(error: str, details: Dict = None):
    """Log an error."""
    session_tracker.log_event("error", error, details=details, success=False)

def log_tool_use(tool_name: str, params: Dict = None):
    """Log a tool usage."""
    session_tracker.log_event("tool_use", f"Used {tool_name}", 
                               details={"tool": tool_name, "params": params or {}})

def log_ai_call(model: str, purpose: str = ""):
    """Log an AI API call."""
    session_tracker.log_event("ai_call", f"Called {model}" + (f" for {purpose}" if purpose else ""),
                               details={"model": model, "purpose": purpose})

def log_language(lang: str):
    """Log language usage."""
    session_tracker.log_event("language", f"Used {lang}", 
                               details={"language": lang})

def set_session_mode(mode: str):
    """Set the session mode."""
    session_tracker.set_mode(mode)

def generate_and_save_report() -> str:
    """Generate and save the session report."""
    return session_tracker.save_report()

def get_session_summary() -> str:
    """Get a brief session summary."""
    return session_tracker.get_summary()