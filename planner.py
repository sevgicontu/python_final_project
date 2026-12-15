class TimetablePlanner:
    def __init__(self):
        self.courses = []

    def add_course(self, course):
        self.courses.append(course)

    def list_courses(self):
        if not self.courses:
            print("No courses added yet.")
        else:
            for course in self.courses:
                print(course)