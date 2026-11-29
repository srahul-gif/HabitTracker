# Habit Tracker

A personal, local-only habit tracker for macOS. Python standard library + SQLite + a single HTML page. No cloud, no accounts, no telemetry.

## Run
    python3 server.py

Then open http://localhost:8765. The server only listens on 127.0.0.1.

## Data
Stored in `~/Library/Application Support/HabitTracker/habits.db`.
Set `HABIT_DATA_DIR` to use a different folder.
