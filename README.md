# Habit Tracker

A personal, local-only habit tracker for macOS. Python standard library + SQLite + a single HTML page. No cloud, no accounts, no telemetry.

## Run
    python3 server.py

Then open http://localhost:8765. The server only listens on 127.0.0.1.

## Data
Stored in `~/Library/Application Support/HabitTracker/habits.db`.
Set `HABIT_DATA_DIR` to use a different folder.

## Screenshots
<img width="1470" height="956" alt="Screenshot-1" src="https://github.com/user-attachments/assets/5a0ec79b-c3dc-4532-8ddf-5e4e692f1ff7" />
<img width="1470" height="956" alt="Screenshot-2" src="https://github.com/user-attachments/assets/98055077-f30e-40b8-8da7-56e34f9921f1" />
