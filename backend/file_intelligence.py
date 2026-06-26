# file_intelligence.py
# ═══════════════════════════════════════════════════════════════════════════════
# FILE SYSTEM INTELLIGENCE for Sweety
# Find files, analyze projects, track recent work, suggest actions
# ═══════════════════════════════════════════════════════════════════════════════

import os
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from collections import defaultdict

from config_v2 import BASE_DIR
from brain import ask_fast

@dataclass
class FileInfo:
    path: str
    name: str
    extension: str
    size: int
    modified: datetime
    created: datetime
    project: Optional[str] = None
    last_opened_by_sweety: Optional[str] = None

class FileIntelligence:
    """
    Smart file system operations:
    - Find recent files by type
    - Track what Boss has been working on
    - Suggest next actions based on file patterns
    - Search across file contents (basic)
    """

    def __init__(self):
        self.cache_file = os.path.join(BASE_DIR, "data", "file_cache.json")
        self.file_cache: Dict[str, FileInfo] = {}
        self.recent_directories: List[str] = []
        self._load_cache()

    def _load_cache(self):
        """Load file cache from disk."""
        try:
            with open(self.cache_file, "r") as f:
                data = json.load(f)
                for path, info in data.items():
                    self.file_cache[path] = FileInfo(
                        path=info["path"],
                        name=info["name"],
                        extension=info["extension"],
                        size=info["size"],
                        modified=datetime.fromisoformat(info["modified"]),
                        created=datetime.fromisoformat(info["created"]),
                        project=info.get("project"),
                        last_opened_by_sweety=info.get("last_opened_by_sweety")
                    )
        except (FileNotFoundError, json.JSONDecodeError):
            self.file_cache = {}

    def _save_cache(self):
        """Save file cache to disk."""
        data = {}
        for path, info in self.file_cache.items():
            data[path] = {
                "path": info.path,
                "name": info.name,
                "extension": info.extension,
                "size": info.size,
                "modified": info.modified.isoformat(),
                "created": info.created.isoformat(),
                "project": info.project,
                "last_opened_by_sweety": info.last_opened_by_sweety
            }
        os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
        with open(self.cache_file, "w") as f:
            json.dump(data, f, indent=2)

    def scan_directory(self, directory: str, extensions: List[str] = None, 
                       max_depth: int = 3) -> List[FileInfo]:
        """Scan a directory for files."""
        results = []
        directory = os.path.expanduser(directory)

        if not os.path.exists(directory):
            return results

        for root, dirs, files in os.walk(directory):
            # Limit depth
            depth = root.count(os.sep) - directory.count(os.sep)
            if depth > max_depth:
                del dirs[:]
                continue

            for filename in files:
                filepath = os.path.join(root, filename)
                _, ext = os.path.splitext(filename)
                ext = ext.lower()

                # Filter by extension if specified
                if extensions and ext not in extensions:
                    continue

                try:
                    stat = os.stat(filepath)
                    info = FileInfo(
                        path=filepath,
                        name=filename,
                        extension=ext,
                        size=stat.st_size,
                        modified=datetime.fromtimestamp(stat.st_mtime),
                        created=datetime.fromtimestamp(stat.st_ctime)
                    )
                    results.append(info)
                    self.file_cache[filepath] = info
                except (OSError, PermissionError):
                    continue

        self._save_cache()
        return results

    def find_recent_files(self, directory: str = "~/Desktop", 
                          extensions: List[str] = None,
                          hours: int = 24, limit: int = 10) -> List[FileInfo]:
        """Find recently modified files."""
        cutoff = datetime.now() - timedelta(hours=hours)

        # Scan if cache is empty or old
        if not self.file_cache:
            self.scan_directory(directory, extensions)

        recent = []
        for info in self.file_cache.values():
            if info.modified > cutoff:
                if extensions is None or info.extension in extensions:
                    recent.append(info)

        # Sort by modification time (newest first)
        recent.sort(key=lambda x: x.modified, reverse=True)
        return recent[:limit]

    def find_by_name(self, name_pattern: str, directory: str = "~/Desktop") -> List[FileInfo]:
        """Find files matching a name pattern."""
        self.scan_directory(directory)

        pattern_lower = name_pattern.lower()
        matches = []

        for info in self.file_cache.values():
            if pattern_lower in info.name.lower():
                matches.append(info)

        return matches

    def get_project_files(self, project_path: str) -> List[FileInfo]:
        """Get all files in a project directory."""
        return self.scan_directory(project_path)

    def track_file_open(self, filepath: str):
        """Track that Sweety opened a file."""
        if filepath in self.file_cache:
            self.file_cache[filepath].last_opened_by_sweety = datetime.now().isoformat()
            self._save_cache()

    def suggest_next_action(self, context: str = "") -> str:
        """Suggest what Boss might want to do next based on recent activity."""
        # Get recent Python files
        recent_py = self.find_recent_files(
            directory="~/Desktop",
            extensions=[".py"],
            hours=48,
            limit=5
        )

        # Get recent projects
        recent_projects = [f for f in self.file_cache.values() 
                          if f.project and f.modified > datetime.now() - timedelta(days=7)]

        suggestions = []

        if recent_py:
            suggestions.append(f"Continue working on {recent_py[0].name}")

        if recent_projects:
            suggestions.append(f"Open project {recent_projects[0].project}")

        # Check if Boss usually codes at this time
        hour = datetime.now().hour
        if 9 <= hour <= 18 and recent_py:
            suggestions.append("Work on your coding project")
        elif hour > 18:
            suggestions.append("Relax and watch something on YouTube")

        if not suggestions:
            return "Boss, what would you like to work on today?"

        return f"Boss, I noticed you might want to: {', '.join(suggestions[:2])}"

    def analyze_project_structure(self, project_path: str) -> Dict:
        """Analyze the structure of a project."""
        files = self.scan_directory(project_path, max_depth=5)

        # Group by extension
        by_extension = defaultdict(list)
        for f in files:
            by_extension[f.extension].append(f.name)

        # Find main files
        main_files = []
        for ext in [".py", ".js", ".html", ".java", ".cpp"]:
            for name in by_extension.get(ext, []):
                if any(x in name.lower() for x in ["main", "app", "index", "server"]):
                    main_files.append(name)

        return {
            "total_files": len(files),
            "extensions": dict(by_extension),
            "main_files": main_files,
            "largest_file": max(files, key=lambda x: x.size).name if files else None,
            "recently_modified": [f.name for f in sorted(files, key=lambda x: x.modified, reverse=True)[:5]]
        }

    def get_work_summary(self, days: int = 7) -> str:
        """Get a summary of what Boss worked on recently."""
        cutoff = datetime.now() - timedelta(days=days)

        recent_files = [f for f in self.file_cache.values() if f.modified > cutoff]
        recent_files.sort(key=lambda x: x.modified, reverse=True)

        if not recent_files:
            return "Boss, I haven't tracked any recent file activity."

        # Group by day
        by_day = defaultdict(list)
        for f in recent_files:
            day = f.modified.strftime("%A, %B %d")
            by_day[day].append(f)

        lines = [f"Your work summary for the last {days} days:", ""]

        for day, files in sorted(by_day.items(), key=lambda x: x[0], reverse=True)[:5]:
            lines.append(f"📅 {day}")
            for f in files[:3]:
                lines.append(f"   📄 {f.name} ({f.extension})")
            lines.append("")

        return "".join(lines)

# Global instance
file_intel = FileIntelligence()

# ── Convenience functions for voice integration ──

def find_recent_python_files(limit: int = 5) -> str:
    """Find recent Python files for Boss."""
    files = file_intel.find_recent_files(
        directory="~/Desktop",
        extensions=[".py"],
        hours=168,  # 7 days
        limit=limit
    )

    if not files:
        return "Boss, I couldn't find any recent Python files."

    lines = ["Recent Python files:"]
    for i, f in enumerate(files, 1):
        time_str = f.modified.strftime("%I:%M %p, %b %d")
        lines.append(f"  {i}. {f.name} (modified {time_str})")

    return "".join(lines)

def find_file_by_name(name: str) -> str:
    """Find a file by name."""
    files = file_intel.find_by_name(name)

    if not files:
        return f"Boss, I couldn't find any files matching '{name}'."

    lines = [f"Found {len(files)} files matching '{name}':"]
    for f in files[:5]:
        lines.append(f"  📄 {f.path}")

    return "".join(lines)

def get_work_summary(days: int = 7) -> str:
    """Get work summary."""
    return file_intel.get_work_summary(days)

def suggest_next_task() -> str:
    """Suggest what to do next."""
    return file_intel.suggest_next_action()