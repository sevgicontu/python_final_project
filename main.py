from course import Course
from planner import TimetablePlanner

planner = TimetablePlanner()

course1 = Course("Python Programming", "COME101", "Monday", "09:00", "11:00")

course2 = Course("Database Systems", "COME202", "Monday", "10:30", "12:00")

course3 = Course("Calculus", "MATH201", "Monday", "11:00", "13:00")

course4 = Course("Physics", "PHYS101", "Tuesday", "09:00", "11:00")

course5 = Course("English", "ENG101", "Monday", "09:30", "10:00")

planner.add_course(course1)
planner.add_course(course2)
planner.add_course(course3)
planner.add_course(course4)
planner.add_course(course5)

print("\n=== My Course Timetable ===")
planner.list_courses()

print("\n=== Input Validation Tests ===")

test_courses = [
    ("", "COME101", "Monday", "09:00", "11:00"),
    ("Python", "", "Monday", "09:00", "11:00"),
    ("Python", "COME101", "Funday", "09:00", "11:00"),
    ("Python", "COME101", "Monday", "25:00", "27:00"),
    ("Python", "COME101", "Monday", "15:00", "10:00"),
    ("Python", "COME101", "Monday", "09:00", "09:00"),
    ("Statistics", "STAT101", "Friday", "10:00", "12:00")
]

for data in test_courses:
    try:
        course = Course(*data)
        print(f"Valid course: {course}")
    except ValueError as error:
        print(f"Error: {error}")


course6 = Course("Statistics", "STAT101", "Monday", "08:00", "09:00")
planner.add_course(course6)

planner.display_timetable()