"""Time bounds and overlap placement for the weekly calendar."""

from dataclasses import dataclass

from core.models import Course


@dataclass(frozen=True)
class CalendarBlock:
    course: Course
    lane: int
    lanes: int


def week_bounds(courses: list[Course]) -> tuple[int, int]:
    """Use a stable daytime grid, extended to whole hours for early or late courses."""
    earliest = min((course.start for course in courses), default=8 * 60)
    latest = max((course.end for course in courses), default=18 * 60)
    return min(8 * 60, earliest // 60 * 60), max(18 * 60, (latest + 59) // 60 * 60)


def day_blocks(courses: list[Course]) -> list[CalendarBlock]:
    """Reuse lanes at touching boundaries. Independent groups take the full column."""
    ordered = sorted(courses, key=lambda course: (course.start, course.end, course.code))
    blocks = []
    occupied = []
    group = []
    for course in ordered:
        if occupied and max(occupied) <= course.start:
            blocks.extend(CalendarBlock(item, lane, len(occupied)) for item, lane in group)
            group.clear()
            occupied.clear()
        lane = next((i for i, end in enumerate(occupied) if end <= course.start), len(occupied))
        if lane == len(occupied):
            occupied.append(course.end)
        else:
            occupied[lane] = course.end
        group.append((course, lane))

    blocks.extend(CalendarBlock(item, lane, len(occupied)) for item, lane in group)
    return blocks
