from course import Course
from planner import TimetablePlanner

planner = TimetablePlanner()

course1 = Course("Python Programming", "COME101", "Monday", "09:00", "11:00")
course2 = Course("Database Systems", "COME202", "Tuesday", "13:00", "15:00")
course3 = Course("Calculus", "MATH201", "Wednesday", "10:00", "12:00")

planner.add_course(course1)
planner.add_course(course2)
planner.add_course(course3)

print("=== Course Timetable Planner ===")
print("\nMy Courses:")

planner.list_courses()