from dataclasses import replace

from core.sample import SAMPLE_COURSES
from core.week_layout import day_blocks, week_bounds


def test_week_bounds_include_early_and_late_classes():
    course = SAMPLE_COURSES[0]
    assert week_bounds([]) == (480, 1080)
    assert week_bounds([replace(course, start=370), replace(course, end=1390)]) == (360, 1440)


def test_week_overlaps_share_columns_only_in_their_time_group():
    course = SAMPLE_COURSES[0]
    courses = [
        replace(course, start=480, end=510),
        replace(course, start=540, end=660),
        replace(course, start=570, end=600),
        replace(course, start=600, end=630),
        replace(course, start=660, end=720),
    ]
    assert [(block.lane, block.lanes) for block in day_blocks(courses)] == [
        (0, 1), (0, 2), (1, 2), (1, 2), (0, 1),
    ]


def test_three_simultaneous_classes_use_distinct_lanes_independently_of_input_order():
    course = SAMPLE_COURSES[0]
    courses = [
        replace(course, code='SIM-C', start=555, end=620),
        replace(course, code='AFTER', start=630, end=690),
        replace(course, code='SIM-B', start=550, end=620),
        replace(course, code='SIM-A', start=540, end=630),
    ]
    by_code = {block.course.code: block for block in day_blocks(courses)}
    assert {by_code[code].lane for code in ('SIM-A', 'SIM-B', 'SIM-C')} == {0, 1, 2}
    assert all(by_code[code].lanes == 3 for code in ('SIM-A', 'SIM-B', 'SIM-C'))
    assert (by_code['AFTER'].lane, by_code['AFTER'].lanes) == (0, 1)
