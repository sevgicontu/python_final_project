from dataclasses import replace

import pytest

from core.drag_drop import snap_time, propose_move
from core.sample import SAMPLE_COURSES


courses = [
    replace(course, id=index)
    for index, course in enumerate(SAMPLE_COURSES, 1)
]


def test_snap_time():
    assert snap_time(543) == 540
    assert snap_time(548) == 555


def test_valid_move():
    course = courses[0]

    moved = propose_move(course, 4, 840, courses)

    assert moved.weekday == 4
    assert moved.start == 840
    assert moved.end == 930


def test_original_course_unchanged():
    course = courses[0]

    propose_move(course, 4, 840, courses)

    assert course.weekday == 0
    assert course.start == 540


def test_conflicting_move():
    with pytest.raises(ValueError, match="Schedule conflict"):
        propose_move(courses[0], 0, 660, courses)


def test_invalid_day():
    with pytest.raises(ValueError):
        propose_move(courses[0], 7, 540, courses)


def test_invalid_time():
    with pytest.raises(ValueError):
        propose_move(courses[0], 0, 1430, courses)