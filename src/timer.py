import json
import os
from datetime import date, timedelta

DATA_FILE = "study_data.json"

class StudyTracker:
    def __init__(self):
        self.focus_minutes = 25
        self.break_minutes = 5
        self.mode = "FOCUS"             # "FOCUS" or "BREAK"
        self.seconds_left = self.focus_minutes * 60
        self.running = False

        self.sessions_today = 0
        self.streak_days = 0
        self.last_study_date = ""
        self.tasks = []                 # List of dicts: {"text": str, "done": bool}
        self.load()

    def load(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.focus_minutes = int(data.get("focus_minutes", 25))
                self.break_minutes = int(data.get("break_minutes", 5))
                self.streak_days = data.get("streak_days", 0)
                self.last_study_date = data.get("last_study_date", "")
                self.tasks = data.get("tasks", [])
                self.seconds_left = self.focus_minutes * 60

                today = str(date.today())
                if self.last_study_date == today:
                    self.sessions_today = data.get("sessions_today", 0)
                else:
                    self.sessions_today = 0
            except (json.JSONDecodeError, IOError, ValueError):
                pass

    def save(self):
        data = {
            "focus_minutes": self.focus_minutes,
            "break_minutes": self.break_minutes,
            "sessions_today": self.sessions_today,
            "streak_days": self.streak_days,
            "last_study_date": self.last_study_date,
            "tasks": self.tasks,
        }
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    # --- Multi-Task Management ---
    def add_task(self, text):
        cleaned = text.strip()
        if cleaned:
            self.tasks.append({"text": cleaned[:48], "done": False})
            self.save()

    def toggle_task(self, index):
        if 0 <= index < len(self.tasks):
            self.tasks[index]["done"] = not self.tasks[index]["done"]
            self.save()

    def remove_task(self, index):
        if 0 <= index < len(self.tasks):
            self.tasks.pop(index)
            self.save()

    def clear_completed_tasks(self):
        self.tasks = [t for t in self.tasks if not t["done"]]
        self.save()

    # --- Custom Durations & Timer ---
    def set_durations(self, focus_mins, break_mins):
        self.focus_minutes = max(1, min(180, int(focus_mins)))
        self.break_minutes = max(1, min(60, int(break_mins)))
        self.reset()
        self.save()

    def complete_focus_session(self):
        today = str(date.today())
        yesterday = str(date.today() - timedelta(days=1))

        if self.last_study_date == yesterday:
            self.streak_days += 1
        elif self.last_study_date != today:
            self.streak_days = 1

        self.last_study_date = today
        self.sessions_today += 1
        self.save()

    def tick(self):
        """Returns True if a timer phase just finished."""
        if not self.running:
            return False

        if self.seconds_left > 0:
            self.seconds_left -= 1
            return False

        if self.mode == "FOCUS":
            self.complete_focus_session()
            self.mode = "BREAK"
            self.seconds_left = self.break_minutes * 60
        else:
            self.mode = "FOCUS"
            self.seconds_left = self.focus_minutes * 60
        return True

    def reset(self):
        self.running = False
        mins = self.focus_minutes if self.mode == "FOCUS" else self.break_minutes
        self.seconds_left = mins * 60

    def formatted_time(self):
        mins, secs = divmod(self.seconds_left, 60)
        return f"{mins:02d}:{secs:02d}"