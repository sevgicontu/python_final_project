"""Map a single day's courses onto the garden path."""
from dataclasses import dataclass
from collections.abc import Iterable
from core.models import Course, validate_course

UNITS_PER_MINUTE = 0.055
PATH_START = 3.8


@dataclass(frozen=True)
class Bed:
    course: Course
    start: float
    end: float
    side: int
    lane: int
    gap_after: float | None

    @property
    def length(self) -> float:
        return self.end - self.start


def format_time(minutes: int) -> str:
    if type(minutes) is not int or not 0 <= minutes <= 1440:
        raise ValueError("minutes must be an integer from 0 to 1440")
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def layout_courses(courses: Iterable[Course]) -> list[Bed]:
    """Lay out one day. Touching intervals can share a side and lane."""
    ordered = sorted(courses, key=lambda c: (c.start, c.end, c.code, c.name, c.id if c.id is not None else -1))
    if not ordered:
        return []
    for course in ordered:
        validate_course(course)
    if len({c.weekday for c in ordered}) != 1:
        raise ValueError("layout_courses expects courses from one day")
    origin = ordered[0].start
    occupied_until: dict[tuple[int, int], int] = {}
    result = []
    for index, course in enumerate(ordered):
        preferred = -1 if index % 2 == 0 else 1
        lane = 0
        while True:
            side = next((s for s in (preferred, -preferred)
                         if occupied_until.get((s, lane), -1) <= course.start), None)
            if side is not None:
                break
            lane += 1
        occupied_until[(side, lane)] = course.end
        start = PATH_START + (course.start - origin) * UNITS_PER_MINUTE
        end = PATH_START + (course.end - origin) * UNITS_PER_MINUTE
        gap = max(0, ordered[index + 1].start - course.end) * UNITS_PER_MINUTE if index + 1 < len(ordered) else None
        result.append(Bed(course, start, end, side, lane, gap))
    return result


def parse_time(value: str) -> int:
    """Parse an HH:MM clock time, including 24:00 at a day's boundary."""
    import re
    if not re.fullmatch(r'[0-9]{2}:[0-9]{2}', value):
        raise ValueError('Enter times as HH:MM')
    hours, minutes = (int(part) for part in value.split(':'))
    if minutes >= 60 or hours > 24 or (hours == 24 and minutes):
        raise ValueError('Enter a valid time from 00:00 to 24:00')
    return hours * 60 + minutes
