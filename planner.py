import persistence


class TimetablePlanner:
    def __init__(self):
        self.courses = []

    def has_conflict(self, new_course):
        for course in self.courses:
            if course.day == new_course.day:
                if (new_course.start_time < course.end_time
                        and new_course.end_time > course.start_time):
                    return True

        return False

    def add_course(self, course):
        if self.has_conflict(course):
            print(f"Conflict detected: {course.name}")
            return False

        self.courses.append(course)
        return True

    def list_courses(self):
        if not self.courses:
            print("No courses added yet.")
        else:
            for course in self.courses:
                print(course)

    def generate_timetable(self):
        days = [
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"
        ]

        timetable = {day: [] for day in days}

        for course in self.courses:
            timetable[course.day].append(course)

        for day in days:
            timetable[day].sort(
                key=lambda course: course.start_time
            )

        return timetable

    def display_timetable(self):
        timetable = self.generate_timetable()

        print("\n=== Weekly Course Timetable ===")

        for day, courses in timetable.items():
            print(f"\n{day.upper()}")

            if not courses:
                print("No scheduled courses.")
            else:
                for course in courses:
                    print(
                        f"{course.start_time} - {course.end_time} | "
                        f"{course.code} - {course.name}"
                    )

    def delete_course(self, course):
        if course in self.courses:
            self.courses.remove(course)
            return True

        return False

    def edit_course(self, old_course, new_course):
        if old_course not in self.courses:
            return False

        for course in self.courses:
            if course is old_course:
                continue

            if course.day == new_course.day:
                if (new_course.start_time < course.end_time
                        and new_course.end_time > course.start_time):
                    return False

        index = self.courses.index(old_course)
        self.courses[index] = new_course

        return True

    def save_courses(self, filename):
        persistence.save_courses(self.courses, filename)

    def load_courses(self, filename):
        loaded_courses = persistence.load_courses(filename)

        temporary_planner = TimetablePlanner()

        for course in loaded_courses:
            if not temporary_planner.add_course(course):
                raise ValueError(
                    f"Schedule conflict in saved data: {course.name}"
                )

        self.courses = temporary_planner.courses