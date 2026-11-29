import json
import os
from datetime import date, timedelta

DATA_FILE = "study_data.json"

class StudyTracker:
    def __init__(self):
        self.focus_duration = 25 * 60   # 25 minutes
        self.break_duration = 5 * 60    # 5 minutes
        self.mode = "FOCUS"             # "FOCUS" or "BREAK"
        self.seconds_left = self.focus_duration
        self.running = False

        self.sessions_today = 0
        self.streak_days = 0
        self.last_study_date = ""
        self.load()

    def load(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.streak_days = data.get("streak_days", 0)
                self.last_study_date = data.get("last_study_date", "")
                today = str(date.today())
                if self.last_study_date == today:
                    self.sessions_today = data.get("sessions_today", 0)
                else:
                    self.sessions_today = 0
            except (json.JSONDecodeError, IOError):
                pass

    def save(self):
        data = {
            "sessions_today": self.sessions_today,
            "streak_days": self.streak_days,
            "last_study_date": self.last_study_date,
        }
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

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

        # Timer reached 00:00
        if self.mode == "FOCUS":
            self.complete_focus_session()
            self.mode = "BREAK"
            self.seconds_left = self.break_duration
        else:
            self.mode = "FOCUS"
            self.seconds_left = self.focus_duration
        return True

    def reset(self):
        self.running = False
        self.seconds_left = self.focus_duration if self.mode == "FOCUS" else self.break_duration

    def formatted_time(self):
        mins, secs = divmod(self.seconds_left, 60)
        return f"{mins:02d}:{secs:02d}"