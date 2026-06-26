# project_manager.py
# ═══════════════════════════════════════════════════════════════════════════════
# PROJECT MANAGEMENT for Sweety
# Create, track, and manage coding projects
# ═══════════════════════════════════════════════════════════════════════════════

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

from config_v2 import PROJECTS_DIR

@dataclass
class Project:
    name: str
    path: str
    project_type: str  # python, web, flutter, etc.
    created_at: str
    last_opened: Optional[str] = None
    files: List[str] = None
    description: str = ""
    status: str = "active"  # active | paused | completed
    tags: List[str] = None

    def __post_init__(self):
        if self.files is None:
            self.files = []
        if self.tags is None:
            self.tags = []

class ProjectManager:
    """Manage Boss's coding projects."""

    def __init__(self):
        self.projects_file = os.path.join(PROJECTS_DIR, "projects.json")
        self.projects: Dict[str, Project] = {}
        self._load()

    def _load(self):
        """Load projects from disk."""
        try:
            with open(self.projects_file, "r") as f:
                data = json.load(f)
                for name, proj_data in data.items():
                    self.projects[name] = Project(**proj_data)
        except (FileNotFoundError, json.JSONDecodeError):
            self.projects = {}

    def _save(self):
        """Save projects to disk."""
        data = {name: asdict(proj) for name, proj in self.projects.items()}
        with open(self.projects_file, "w") as f:
            json.dump(data, f, indent=2)

    def create_project(self, name: str, project_type: str = "python", 
                       description: str = "", path: str = None) -> str:
        """Create a new project with template structure."""

        if name in self.projects:
            return f"Project '{name}' already exists Boss."

        # Determine path
        if path is None:
            path = os.path.join(PROJECTS_DIR, name)

        # Create directory structure
        os.makedirs(path, exist_ok=True)

        # Get template
        from config_v2 import PROJECTS
        template = PROJECTS["templates"].get(project_type, {})

        # Create folders
        for folder in template.get("folders", []):
            os.makedirs(os.path.join(path, folder), exist_ok=True)

        # Create files
        for filename in template.get("files", []):
            filepath = os.path.join(path, filename)
            if not os.path.exists(filepath):
                with open(filepath, "w") as f:
                    if filename == "README.md":
                        f.write(f"# {name}\n\n{description}\n")
                    elif filename == ".gitignore":
                        f.write("__pycache__/\n*.pyc\n.env\n")
                    elif filename == "requirements.txt":
                        f.write("# Add your dependencies here\n")

        # Track project
        project = Project(
            name=name,
            path=path,
            project_type=project_type,
            created_at=datetime.now().isoformat(),
            description=description
        )
        self.projects[name] = project
        self._save()

        return f"Created project '{name}' ({project_type}) at {path}, Boss."

    def open_project(self, name: str) -> str:
        """Open a project in VS Code."""
        if name not in self.projects:
            # Try fuzzy match
            matches = [n for n in self.projects.keys() if name.lower() in n.lower()]
            if len(matches) == 1:
                name = matches[0]
            elif len(matches) > 1:
                return f"Found multiple matches: {', '.join(matches)}. Which one Boss?"
            else:
                return f"Project '{name}' not found Boss."

        project = self.projects[name]
        project.last_opened = datetime.now().isoformat()
        self._save()

        # Open in VS Code
        try:
            import subprocess
            subprocess.Popen(["code", project.path])
            return f"Opened project '{name}' in VS Code, Boss."
        except Exception as e:
            return f"Could not open VS Code: {e}"

    def list_projects(self) -> str:
        """List all projects."""
        if not self.projects:
            return "No projects yet Boss. Say 'create project [name]' to start one."

        lines = ["Your projects, Boss:"]
        for name, proj in self.projects.items():
            status_icon = "🟢" if proj.status == "active" else "⏸️" if proj.status == "paused" else "✅"
            last = proj.last_opened[:10] if proj.last_opened else "Never"
            lines.append(f"  {status_icon} {name} ({proj.project_type}) — last opened: {last}")

        return "\n".join(lines)

    def get_project_info(self, name: str) -> str:
        """Get detailed info about a project."""
        if name not in self.projects:
            return f"Project '{name}' not found."

        proj = self.projects[name]
        lines = [
            f"📁 Project: {proj.name}",
            f"   Type: {proj.project_type}",
            f"   Path: {proj.path}",
            f"   Status: {proj.status}",
            f"   Created: {proj.created_at[:10]}",
            f"   Description: {proj.description or 'None'}",
            f"   Files: {len(proj.files)} tracked",
        ]
        return "\n".join(lines)

    def delete_project(self, name: str, confirm: bool = False) -> str:
        """Delete a project (with confirmation)."""
        if name not in self.projects:
            return f"Project '{name}' not found."

        if not confirm:
            return f"Are you sure you want to delete '{name}'? Say 'confirm delete {name}'."

        proj = self.projects[name]

        # Remove from tracking
        del self.projects[name]
        self._save()

        # Optionally delete files too
        # import shutil
        # shutil.rmtree(proj.path)

        return f"Project '{name}' removed from tracking Boss. Files still at {proj.path}."

    def add_file_to_project(self, project_name: str, file_path: str) -> str:
        """Track a file as part of a project."""
        if project_name not in self.projects:
            return f"Project '{project_name}' not found."

        proj = self.projects[project_name]
        if file_path not in proj.files:
            proj.files.append(file_path)
            self._save()

        return f"Added {file_path} to project '{project_name}'."

    def search_in_projects(self, query: str) -> str:
        """Search across all projects."""
        results = []
        for name, proj in self.projects.items():
            if query.lower() in name.lower() or query.lower() in proj.description.lower():
                results.append(f"  📁 {name} ({proj.project_type})")
            # Search in files
            for f in proj.files:
                if query.lower() in f.lower():
                    results.append(f"  📄 {f} in {name}")

        if not results:
            return f"No projects or files matching '{query}' found."

        return "Found:\n" + "\n".join(results[:10])

# Global instance
pm = ProjectManager()

# ── Handlers for voice_sweety.py integration ──

def handle_project_command(user_text: str, lang: str = "en") -> Optional[str]:
    """Parse and handle project-related commands."""
    text_lower = user_text.lower().strip()

    # Create project
    if any(p in text_lower for p in ["create project", "new project", "start project", "naya project"]):
        # Extract name
        words = text_lower.split()
        if "project" in words:
            idx = words.index("project")
            name = " ".join(words[idx+1:]).strip() if idx+1 < len(words) else None
            if name:
                # Detect type
                ptype = "python"
                if any(w in text_lower for w in ["web", "website", "html"]):
                    ptype = "web"
                elif any(w in text_lower for w in ["flutter", "mobile", "app"]):
                    ptype = "flutter"

                return pm.create_project(name, ptype)
        return "What should I name the project Boss?"

    # Open project
    if any(p in text_lower for p in ["open project", "project kholo", "load project"]):
        words = text_lower.split()
        if "project" in words:
            idx = words.index("project")
            name = " ".join(words[idx+1:]).strip() if idx+1 < len(words) else None
            if name:
                return pm.open_project(name)
        return "Which project Boss?"

    # List projects
    if any(p in text_lower for p in ["list projects", "my projects", "show projects", "projects dikhao"]):
        return pm.list_projects()

    # Project info
    if any(p in text_lower for p in ["project info", "about project", "project details"]):
        words = text_lower.split()
        for i, w in enumerate(words):
            if w in pm.projects:
                return pm.get_project_info(w)
        return "Which project Boss?"

    # Search projects
    if any(p in text_lower for p in ["search project", "find project", "project search"]):
        query = text_lower.replace("search project", "").replace("find project", "").strip()
        if query:
            return pm.search_in_projects(query)
        return "What should I search for Boss?"

    return None