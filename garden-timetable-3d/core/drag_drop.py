from dataclasses import replace

from core.models import validate_course


def snap_time(minutes, interval=15):
    """Snap time to the nearest 15-minute interval."""
    return int((minutes + interval / 2) // interval) * interval


def propose_move(course, new_day, new_start, courses):
    """Create and validate a proposed course movement."""

    duration = course.end - course.start
    new_end = new_start + duration

    moved_course = replace(
        course,
        weekday=new_day,
        start=new_start,
        end=new_end
    )

    validate_course(moved_course)

    for other in courses:

        if other.id == course.id:
            continue

        if other.weekday != new_day:
            continue

        if new_start < other.end and new_end > other.start:
            raise ValueError(
                f"Schedule conflict with {other.name}."
            )

    return moved_course