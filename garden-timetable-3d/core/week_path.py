"""One continuous arc, seven independent daily time origins."""
from dataclasses import dataclass, replace
from datetime import date
from bisect import bisect_right

from core.time_mapping import Bed, layout_courses

EXIT = 6.5
QUIET_WALK = 15.


def opening_day(monday=False, today=None):
    return 0 if monday else (today or date.today()).weekday()


@dataclass(frozen=True)
class Section:
    day: int
    start: float
    end: float
    beds: tuple[Bed, ...]

    @property
    def length(self):
        return self.end - self.start

    @property
    def picnic(self):
        return self.end - 3.8


class WeekPath:
    def __init__(self, courses):
        self.sections = []
        start = 0.
        courses = tuple(courses)
        for day in range(7):
            local = layout_courses(c for c in courses if c.weekday == day)
            beds = tuple(replace(b, start=b.start + start, end=b.end + start) for b in local)
            end = max((b.end for b in beds), default=start + QUIET_WALK) + EXIT
            self.sections.append(Section(day, start, end, beds))
            start = end
        self.starts = tuple(s.start for s in self.sections)
        self.length = start

    def section_at(self, distance):
        return self.sections[max(0, bisect_right(self.starts, distance) - 1)]

    def entry(self, day):
        if type(day) is not int or not 0 <= day < 7:
            raise ValueError('Invalid day')
        return self.starts[day]
