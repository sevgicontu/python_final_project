from datetime import datetime


class Course:
    def __init__(self, name, code, day, start_time, end_time):
        if not name.strip():
            raise ValueError("Course name cannot be empty.")

        if not code.strip():
            raise ValueError("Course code cannot be empty.")

        valid_days = [
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"
        ]

        if day not in valid_days:
            raise ValueError("Invalid day.")

        try:
            start = datetime.strptime(start_time, "%H:%M")
            end = datetime.strptime(end_time, "%H:%M")
        except ValueError:
            raise ValueError("Invalid time format. Use HH:MM.")

        if start >= end:
            raise ValueError("End time must be after start time.")

        self.name = name.strip()
        self.code = code.strip()
        self.day = day
        self.start_time = start.strftime("%H:%M")
        self.end_time = end.strftime("%H:%M")

    def __str__(self):
        return f"{self.code} - {self.name} | {self.day} | {self.start_time} - {self.end_time}"