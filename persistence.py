import json
import os
import tempfile
from pathlib import Path

from course import Course


REQUIRED_FIELDS = (
    "name",
    "code",
    "day",
    "start_time",
    "end_time"
)


def serialize_course(course):
    return {
        "name": course.name,
        "code": course.code,
        "day": course.day,
        "start_time": course.start_time,
        "end_time": course.end_time
    }


def deserialize_course(data):
    if not isinstance(data, dict):
        raise ValueError("Course data must be an object.")

    for field in REQUIRED_FIELDS:
        if field not in data:
            raise ValueError(f"Missing required field: {field}")

        if not isinstance(data[field], str):
            raise ValueError(f"Invalid data type: {field}")

    return Course(
        data["name"],
        data["code"],
        data["day"],
        data["start_time"],
        data["end_time"]
    )


def save_courses(courses, filename):
    data = [serialize_course(course) for course in courses]
    target = Path(filename)
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=target.parent,
            suffix=".tmp",
            delete=False
        ) as file:
            temp_path = Path(file.name)

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

        os.replace(temp_path, target)

    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def load_courses(filename):
    with open(filename, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Timetable data must be a list.")

    courses = []

    for index, item in enumerate(data, start=1):
        try:
            courses.append(deserialize_course(item))
        except ValueError as error:
            raise ValueError(
                f"Invalid course at position {index}: {error}"
            ) from error

    return courses