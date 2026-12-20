from datetime import datetime


DAYS = (
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
)


def filter_courses(courses, day="All", query=""):
    query = query.strip().casefold()

    return [
        course for course in courses
        if (day == "All" or course.day == day)
        and (
            query in course.name.casefold()
            or query in course.code.casefold()
        )
    ]


def time_to_minutes(value):
    time = datetime.strptime(value, "%H:%M")
    return time.hour * 60 + time.minute


def minutes_to_time(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def find_free_slots(
    courses, day, start_time="08:00", end_time="18:00"
):
    if day not in DAYS:
        raise ValueError("Invalid day.")

    start = time_to_minutes(start_time)
    end = time_to_minutes(end_time)

    if start >= end:
        raise ValueError("Invalid daily time range.")

    daily_courses = sorted(
        filter_courses(courses, day),
        key=lambda course: course.start_time
    )

    free_slots = []
    current = start

    for course in daily_courses:
        course_start = time_to_minutes(course.start_time)
        course_end = time_to_minutes(course.end_time)

        if course_end <= start or course_start >= end:
            continue

        course_start = max(course_start, start)
        course_end = min(course_end, end)

        if course_start > current:
            free_slots.append((
                minutes_to_time(current),
                minutes_to_time(course_start)
            ))

        current = max(current, course_end)

    if current < end:
        free_slots.append((
            minutes_to_time(current),
            minutes_to_time(end)
        ))

    return free_slots