"""Domain models for Garden Timetable."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Course:
    id: int | None
    weekday: int
    name: str
    code: str
    start: int
    end: int
    room: str
    instructor: str
    notes: str
    color: tuple[int, int, int]
    species: str


def validate_course(course: Course) -> None:
    """Raise ValueError for an invalid course. Overlapping courses are allowed."""
    if type(course.weekday) is not int or not 0 <= course.weekday <= 6:
        raise ValueError("weekday must be an integer from 0 to 6")
    if type(course.start) is not int or type(course.end) is not int or not 0 <= course.start < course.end <= 1440:
        raise ValueError("times must satisfy 0 <= start < end <= 1440")
    if not isinstance(course.name, str) or not course.name.strip():
        raise ValueError("course name is required")
    if not isinstance(course.code, str) or not course.code.strip():
        raise ValueError("course code is required")
    if not isinstance(course.color, tuple) or len(course.color) != 3 or any(type(c) is not int or not 0 <= c <= 255 for c in course.color):
        raise ValueError("color must be an RGB tuple with values from 0 to 255")
    if not isinstance(course.species, str) or not course.species.strip():
        raise ValueError("species is required")
    if any(not isinstance(value, str) for value in (course.room, course.instructor, course.notes)):
        raise ValueError("room, instructor and notes must be strings")
