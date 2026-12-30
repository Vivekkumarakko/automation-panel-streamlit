import json
import platform
import shutil
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / ".data"
DATA.mkdir(exist_ok=True)
DB = DATA / "runs.sqlite3"

st.set_page_config(page_title="Automation Operations", page_icon=":material/tune:", layout="wide")


def connect():
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS runs (
        id INTEGER PRIMARY KEY, task TEXT NOT NULL, started TEXT NOT NULL,
        status TEXT NOT NULL, duration REAL NOT NULL, output TEXT NOT NULL
    )""")
    return db


def system_report():
    usage = shutil.disk_usage(ROOT)
    return {
        "Operating system": platform.platform(),
        "Python": sys.version.split()[0],
        "Architecture": platform.machine(),
        "Disk free (GiB)": round(usage.free / 2**30, 2),
    }


def disk_report():
    usage = shutil.disk_usage(ROOT)
    return {"Path": str(ROOT), "Total GiB": round(usage.total / 2**30, 2),
            "Used GiB": round(usage.used / 2**30, 2),
            "Free GiB": round(usage.free / 2**30, 2)}


def file_inventory():
    files = [p for p in ROOT.iterdir() if p.is_file()]
    return {"Directory": str(ROOT), "Files": len(files),
            "Names": sorted(p.name for p in files)}


TASKS = {
    "System report": ("Collect operating system and runtime information.", system_report, "Monitor"),
    "Disk usage": ("Check available storage in the project directory.", disk_report, "Monitor"),
    "File inventory": ("List files in the project root without changing them.", file_inventory, "Inventory"),
}


def execute(task):
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    clock = time.perf_counter()
    try:
        output = TASKS[task][1]()
        status = "Success"
    except Exception as exc:
        output = {"Error": str(exc)}
        status = "Failed"
    duration = round(time.perf_counter() - clock, 4)
    with connect() as db:
        db.execute("INSERT INTO runs (task, started, status, duration, output) VALUES (?, ?, ?, ?, ?)",
                   (task, started, status, duration, json.dumps(output, indent=2)))
    return status, output


def history():
    with connect() as db:
        return [dict(row) for row in db.execute("SELECT * FROM runs ORDER BY id DESC")]


st.markdown("""<style>
.block-container {max-width: 1250px; padding-top: 2rem;}
[data-testid="stMetric"] {border: 1px solid #dce3e8; border-radius: 8px; padding: 16px;}
</style>""", unsafe_allow_html=True)
st.caption("OPERATIONS WORKSPACE")
st.title("Automation panel")
st.write("Run approved local checks and review their execution records.")

rows = history()
success = sum(r["status"] == "Success" for r in rows)
cols = st.columns(4)
cols[0].metric("Available tasks", len(TASKS))
cols[1].metric("Total runs", len(rows))
cols[2].metric("Successful", success)
cols[3].metric("Failed", len(rows) - success)

run_tab, history_tab, about_tab = st.tabs(["Run tasks", "Run history", "Configuration"])
with run_tab:
    st.subheader("Task runner")
    task = st.selectbox("Task", list(TASKS))
    description, _, category = TASKS[task]
    st.caption(f"{category} / {description}")
    if st.button("Run task", type="primary", icon=":material/play_arrow:"):
        status, output = execute(task)
        st.session_state["last_result"] = (task, status, output)
        st.rerun()
    if "last_result" in st.session_state:
        name, status, output = st.session_state["last_result"]
        if status == "Success":
            st.success(f"{name} completed successfully.")
        else:
            st.error(f"{name} failed.")
        st.json(output)
        st.download_button("Download result", json.dumps(output, indent=2),
                           file_name=f"{name.lower().replace(' ', '-')}.json",
                           mime="application/json")
with history_tab:
    st.subheader("Execution history")
    rows = history()
    if not rows:
        st.info("No runs yet. Start a task to create a record.")
    else:
        import pandas as pd

        frame = pd.DataFrame(rows)
        st.dataframe(frame[["id", "task", "started", "status", "duration"]],
                     hide_index=True, use_container_width=True)
        run_id = st.selectbox("Inspect run", [r["id"] for r in rows])
        record = next(r for r in rows if r["id"] == run_id)
        st.json(json.loads(record["output"]))
        st.download_button("Export history", json.dumps(rows, indent=2),
                           "run-history.json", "application/json")
with about_tab:
    st.subheader("Configuration")
    st.write("Tasks are defined in the application source. No arbitrary shell commands are accepted.")
    st.write("Run records are stored locally in SQLite.")
    st.code(str(DB), language=None)
    st.dataframe([{"Task": name, "Category": item[2], "Description": item[0]}
                  for name, item in TASKS.items()], hide_index=True, use_container_width=True)
