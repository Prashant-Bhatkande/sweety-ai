# ─────────────────────────────────────────────────────────────────────────────
# reporter.py
# Auto session report generator for Sweety.
# Boss says "generate report" — Sweety creates a PDF progress report.
# ─────────────────────────────────────────────────────────────────────────────

import os
import json
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER

from memory import load_memory
from brain import ask_fast

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
REPORTS_DIR = os.path.join(BASE_DIR, "..", "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

# ─────────────────────────────────────────────
# Styles
# ─────────────────────────────────────────────
title_s = ParagraphStyle("t",  fontName="Helvetica-Bold",    fontSize=22, textColor=colors.HexColor("#1a1a1a"), spaceAfter=4)
sub_s   = ParagraphStyle("s",  fontName="Helvetica",         fontSize=11, textColor=colors.HexColor("#666666"), spaceAfter=16)
h2_s    = ParagraphStyle("h2", fontName="Helvetica-Bold",    fontSize=13, textColor=colors.HexColor("#1a1a1a"), spaceBefore=18, spaceAfter=6)
h3_s    = ParagraphStyle("h3", fontName="Helvetica-Bold",    fontSize=11, textColor=colors.HexColor("#444444"), spaceBefore=12, spaceAfter=4)
body_s  = ParagraphStyle("b",  fontName="Helvetica",         fontSize=10, textColor=colors.HexColor("#333333"), leading=16, spaceAfter=4)
note_s  = ParagraphStyle("n",  fontName="Helvetica-Oblique", fontSize=9,  textColor=colors.HexColor("#888888"), spaceAfter=4)

def hr():
    return HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#dddddd"), spaceAfter=10, spaceBefore=4)

def two_col(rows, c1=5.5*cm, c2=10*cm):
    cells = [[
        Paragraph(a, ParagraphStyle("a", fontName="Helvetica-Bold", fontSize=10, textColor=colors.HexColor("#1a1a1a"))),
        Paragraph(b, ParagraphStyle("b", fontName="Helvetica",      fontSize=9,  textColor=colors.HexColor("#666666")))
    ] for a,b in rows]
    t = Table(cells, colWidths=[c1, c2])
    t.setStyle(TableStyle([
        ("ROWBACKGROUNDS",(0,0),(-1,-1),[colors.HexColor("#fafafa"),colors.HexColor("#f2f2f2")]),
        ("LEFTPADDING",(0,0),(-1,-1),8),("RIGHTPADDING",(0,0),(-1,-1),8),
        ("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6),
        ("BOX",(0,0),(-1,-1),0.5,colors.HexColor("#dddddd")),
        ("LINEBELOW",(0,0),(-1,-1),0.3,colors.HexColor("#e8e8e8")),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
    ]))
    return t


# ─────────────────────────────────────────────
# Session tracker — tracks what happened
# ─────────────────────────────────────────────
class SessionTracker:
    def __init__(self):
        self.reset()

    def reset(self):
        self.start_time      = datetime.now()
        self.commands        = []
        self.tools_used      = []
        self.searches        = []
        self.memories_saved  = []
        self.errors          = []

    def log_command(self, text):
        self.commands.append(text)

    def log_tool(self, tool, result):
        self.tools_used.append({"tool": tool, "result": result})

    def log_search(self, query):
        self.searches.append(query)

    def log_memory(self, key, value):
        self.memories_saved.append({"key": key, "value": value})

    def log_error(self, error):
        self.errors.append(str(error))


# Global session tracker — imported by voice_sweety.py
session = SessionTracker()


# ─────────────────────────────────────────────
# AI summary of the session
# ─────────────────────────────────────────────
def generate_session_summary(tracker):
    """Ask AI to summarize what happened this session."""
    if not tracker.commands:
        return "No commands were given this session."

    commands_text = "\n".join(f"- {c}" for c in tracker.commands[-20:])
    tools_text    = "\n".join(f"- {t['tool']}: {t['result']}" for t in tracker.tools_used)
    searches_text = "\n".join(f"- {s}" for s in tracker.searches)

    prompt = f"""Summarize this Sweety AI assistant session in 3-4 sentences.
Be factual and concise. No bullet points.

Commands given by Boss:
{commands_text}

Tools used:
{tools_text if tools_text else 'None'}

Searches performed:
{searches_text if searches_text else 'None'}
"""
    try:
        return ask_fast([
            {"role": "system", "content": "Summarize AI assistant sessions factually in 3-4 sentences."},
            {"role": "user",   "content": prompt},
        ])
    except:
        return "Session summary unavailable."


# ─────────────────────────────────────────────
# Generate PDF report
# ─────────────────────────────────────────────
def generate_report(tracker=None):
    """
    Generate a PDF session report.
    Returns the path to the generated PDF.
    """
    if tracker is None:
        tracker = session

    now      = datetime.now()
    filename = f"sweety_report_{now.strftime('%Y%m%d_%H%M%S')}.pdf"
    output   = os.path.join(REPORTS_DIR, filename)

    doc = SimpleDocTemplate(
        output, pagesize=A4,
        leftMargin=2.2*cm, rightMargin=2.2*cm,
        topMargin=2.2*cm,  bottomMargin=2.2*cm
    )

    duration = now - tracker.start_time
    hours    = int(duration.total_seconds() // 3600)
    minutes  = int((duration.total_seconds() % 3600) // 60)
    dur_str  = f"{hours}h {minutes}m" if hours else f"{minutes}m"

    story = []

    # ── Header ──────────────────────────────
    story.append(Paragraph("Sweety — Session Report", title_s))
    story.append(Paragraph(
        f"Date: {now.strftime('%Y-%m-%d')}   |   "
        f"Time: {now.strftime('%H:%M')}   |   "
        f"Duration: {dur_str}",
        sub_s
    ))
    story.append(hr())

    # ── Summary ──────────────────────────────
    story.append(Paragraph("Session summary", h2_s))
    summary = generate_session_summary(tracker)
    story.append(Paragraph(summary, body_s))
    story.append(Spacer(1, 6))

    # ── Commands ─────────────────────────────
    story.append(Paragraph("Commands given this session", h2_s))
    if tracker.commands:
        rows = [(f"{i+1}.", cmd) for i, cmd in enumerate(tracker.commands)]
        story.append(two_col(rows, c1=0.8*cm, c2=14.8*cm))
    else:
        story.append(Paragraph("No commands recorded.", body_s))
    story.append(Spacer(1, 6))

    # ── Tools ────────────────────────────────
    if tracker.tools_used:
        story.append(Paragraph("Tools used", h2_s))
        rows = [(t["tool"], t["result"]) for t in tracker.tools_used]
        story.append(two_col(rows))
        story.append(Spacer(1, 6))

    # ── Searches ─────────────────────────────
    if tracker.searches:
        story.append(Paragraph("Searches performed", h2_s))
        rows = [(f"{i+1}.", s) for i, s in enumerate(tracker.searches)]
        story.append(two_col(rows, c1=0.8*cm, c2=14.8*cm))
        story.append(Spacer(1, 6))

    # ── Memories saved ───────────────────────
    if tracker.memories_saved:
        story.append(Paragraph("Memories saved", h2_s))
        rows = [(m["key"].replace("_", " "), m["value"]) for m in tracker.memories_saved]
        story.append(two_col(rows))
        story.append(Spacer(1, 6))

    # ── Current memory ───────────────────────
    story.append(Paragraph("What Sweety knows about Boss", h2_s))
    memory = load_memory()
    prefs  = memory.get("preferences", {})
    if prefs:
        rows = [(k.replace("_", " "), str(v)) for k, v in prefs.items()]
        story.append(two_col(rows))
    else:
        story.append(Paragraph("No preferences saved yet.", body_s))
    story.append(Spacer(1, 6))

    # ── Errors ───────────────────────────────
    if tracker.errors:
        story.append(Paragraph("Errors encountered", h2_s))
        rows = [(f"{i+1}.", e) for i, e in enumerate(tracker.errors)]
        story.append(two_col(rows, c1=0.8*cm, c2=14.8*cm))
        story.append(Spacer(1, 6))

    # ── Stats ────────────────────────────────
    story.append(Paragraph("Session statistics", h2_s))
    story.append(two_col([
        ("Total commands",   str(len(tracker.commands))),
        ("Tools used",       str(len(tracker.tools_used))),
        ("Searches done",    str(len(tracker.searches))),
        ("Memories saved",   str(len(tracker.memories_saved))),
        ("Errors",           str(len(tracker.errors))),
        ("Session duration", dur_str),
    ]))

    story.append(hr())
    story.append(Paragraph(f"Sweety Project  —  auto-generated  —  {now.strftime('%Y-%m-%d %H:%M')}", note_s))

    doc.build(story)
    print(f"Report saved: {output}")
    return output


# ─────────────────────────────────────────────
# Check if Boss is asking for a report
# ─────────────────────────────────────────────
REPORT_TRIGGERS = [
    "generate report", "session report", "make report",
    "create report", "save report", "report banao",
    "report generate karo", "aaj ka report",
    "progress report", "what did we do",
]

def is_report_request(text_lower):
    return any(trigger in text_lower for trigger in REPORT_TRIGGERS)


def handle_report(lang="en"):
    """Generate report and return voice reply."""
    try:
        path = generate_report()
        filename = os.path.basename(path)
        if lang == "hi":
            return f"Boss, report ready hai. Reports folder mein save ho gaya hai."
        return f"Report generated Boss. Saved to reports folder."
    except Exception as e:
        print(f"Report error: {e}")
        if lang == "hi":
            return "Boss, report generate karne mein problem aaya."
        return "Sorry Boss, could not generate the report."