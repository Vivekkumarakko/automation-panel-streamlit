# Streamlit Automation Panel

A local operations dashboard for running predefined, read-only checks and reviewing results. It includes system information, disk usage, file inventory, SQLite run history and JSON exports.

## Concept

An automation panel provides a single interface for repeatable operational checks. Streamlit renders the controls and results, while an allowlisted task registry maps selections to Python functions. Each execution records its timestamp, duration, status and output in SQLite. The history view reads those records and supports JSON export.

The tasks are read-only checks. The app does not accept arbitrary commands or provide multi-user access.

## Screenshots

![Successful system report](screenshots/01-system-report.png)

![Execution history](screenshots/02-run-history.png)

## PDF

See [the step-by-step walkthrough](Streamlit-Automation-Panel-Walkthrough.pdf).

## Run locally

Use Python 3.10 or newer:

```bash
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS use `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. Select a task and press Run task. Use Run history to inspect and export records.

## Design

Tasks are allowlisted Python functions, not user-supplied shell commands. Records are stored in `.data/runs.sqlite3` and are excluded from Git. This is a local single-user demo; add authentication and authorization before exposing it to a network.
