from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent
PAGES = [
    ("Concept", [
        "An automation panel provides a central interface for repeatable checks.",
        "Streamlit renders task controls, results and history.",
        "An allowlist maps task names to Python functions.",
        "SQLite stores each run's timestamp, duration, status and output.",
        "The demo performs read-only checks and does not accept shell commands.",
    ], None),
    ("Install and start", [
        "Create and activate a Python virtual environment:",
        "python -m venv .venv",
        "Windows PowerShell: .\\.venv\\Scripts\\Activate.ps1",
        "Linux/macOS: source .venv/bin/activate",
        "python -m pip install -r requirements.txt",
        "python -m streamlit run app.py",
        "Open the local URL printed by Streamlit.",
    ], None),
    ("Run a task", [
        "Select System report and press Run task.",
        "The panel shows the result and updates the success counters.",
        "Download result exports the output as JSON.",
    ], "01-system-report.png"),
    ("Review history", [
        "Open Run history to inspect previous executions.",
        "Select a run to view its output or export the history.",
        "Records are stored locally in .data/runs.sqlite3.",
        "Add authentication before exposing the panel to a network.",
    ], "02-run-history.png"),
]


def build():
    w, h = A4
    pdf = canvas.Canvas(str(ROOT / "Streamlit-Automation-Panel-Walkthrough.pdf"), pagesize=A4)
    pdf.setTitle("Streamlit Automation Panel")
    for i, (title, lines, screenshot) in enumerate(PAGES, 1):
        pdf.setFillColor(colors.HexColor("#17324d"))
        pdf.rect(0, h - 12, w, 12, fill=1, stroke=0)
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(36, h - 43, "STREAMLIT / AUTOMATION LAB")
        pdf.setFont("Helvetica-Bold", 24)
        pdf.drawString(36, h - 85, f"{i}. {title}")
        y = h - 125
        for line in lines:
            pdf.setFont("Helvetica", 11)
            pdf.drawString(36, y, line)
            y -= 23
        if screenshot:
            pdf.drawImage(str(ROOT / "screenshots" / screenshot), 36, y - 320,
                          width=w - 72, height=300, preserveAspectRatio=True, anchor="c")
        pdf.setFont("Helvetica", 10)
        pdf.drawString(36, 25, "Streamlit Automation Panel")
        pdf.drawRightString(w - 36, 25, f"{i} / {len(PAGES)}")
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    build()
