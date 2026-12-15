class Course:
    def __init__(self, name, code, day, start_time, end_time):
        self.name = name
        self.code = code
        self.day = day
        self.start_time = start_time
        self.end_time = end_time

    def __str__(self):
        return f"{self.code} - {self.name} | {self.day} | {self.start_time} - {self.end_time}"