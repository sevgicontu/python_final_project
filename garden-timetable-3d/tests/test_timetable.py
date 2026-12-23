from dataclasses import replace

import pytest

from core.models import Course, validate_course
from core.time_mapping import format_time, layout_courses


def course(**changes):
    base = Course(None, 0, "Algorithms", "CS 301", 540, 630, "204", "Reed", "", (145, 102, 194), "foxglove")
    return replace(base, **changes)


def test_layout_preserves_duration_and_gaps():
    beds = layout_courses([course(start=660, end=780), course()])
    assert beds[0].start == pytest.approx(3.8)
    assert beds[0].length == pytest.approx(90 * .055)
    assert beds[0].gap_after == pytest.approx(30 * .055)
    assert beds[1].start == pytest.approx(3.8 + 120 * .055)
    assert beds[1].length == pytest.approx(120 * .055)
    assert beds[1].gap_after is None
    assert [b.side for b in beds] == [-1, 1]


def test_overlaps_use_distinct_lanes_and_reuse_finished_slots():
    courses = [course(code=str(i), start=540, end=600) for i in range(4)]
    courses.append(course(code="later", start=600, end=660))
    beds = layout_courses(reversed(courses))
    assert len({(b.side, b.lane) for b in beds[:4]}) == 4
    assert {b.lane for b in beds[:4]} == {0, 1}
    assert beds[4].lane == 0
    assert beds[0].gap_after == 0
    assert beds == layout_courses(courses)


def test_empty_and_mixed_days():
    assert layout_courses([]) == []
    with pytest.raises(ValueError):
        layout_courses([course(), course(weekday=1)])


@pytest.mark.parametrize("changes", [
    {"weekday": -1}, {"weekday": 7}, {"weekday": True},
    {"start": -1}, {"end": 540}, {"end": 1441}, {"start": 540.5},
    {"name": " "}, {"code": ""}, {"color": (256, 0, 0)},
    {"color": (1, 2)}, {"species": ""}, {"room": None},
])
def test_invalid_course(changes):
    with pytest.raises(ValueError):
        validate_course(course(**changes))


def test_time_format():
    assert format_time(0) == "00:00"
    assert format_time(540) == "09:00"
    assert format_time(1440) == "24:00"
    for invalid in (-1, 1441, 1.5, True):
        with pytest.raises(ValueError):
            format_time(invalid)
