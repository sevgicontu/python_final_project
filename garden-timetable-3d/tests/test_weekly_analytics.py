from dataclasses import replace

from core.sample import SAMPLE_COURSES
from core.weekly_analytics import (
    merge_intervals,
    daily_stats,
    weekly_stats,
    find_free_slots,
    course_distribution,
    workload_heatmap,
    busiest_days
)


def test_merge_intervals():
    intervals = [(540, 660), (600, 720)]

    assert merge_intervals(intervals) == [(540, 720)]


def test_daily_stats():
    stats = daily_stats(SAMPLE_COURSES, 0)

    assert stats["sessions"] == 3
    assert stats["busy_minutes"] == 360
    assert stats["break_minutes"] == 90


def test_weekly_stats():
    stats = weekly_stats(SAMPLE_COURSES)

    assert stats["total_sessions"] == 10
    assert stats["total_busy_minutes"] == 1140
    assert stats["total_break_minutes"] == 315
    assert stats["free_days"] == 2
    assert stats["longest_break"] == 90


def test_free_slots():
    slots = find_free_slots(
        SAMPLE_COURSES, 0, minimum=60
    )

    assert slots == [
        (480, 540),
        (780, 840),
        (990, 1080)
    ]


def test_course_distribution():
    course = SAMPLE_COURSES[0]
    second_session = replace(course, weekday=4)

    result = course_distribution(
        [course, second_session]
    )

    assert len(result) == 1
    assert result[0]["sessions"] == 2
    assert result[0]["minutes"] == 180


def test_workload_heatmap():
    heatmap = workload_heatmap(SAMPLE_COURSES)

    assert len(heatmap) == 7
    assert heatmap[0] == [
        0, 60, 30, 60, 60,
        0, 60, 60, 30, 0
    ]


def test_busiest_day():
    result = busiest_days(SAMPLE_COURSES)

    assert result[0]["day"] == 0
    assert result[0]["busy_minutes"] == 360


def test_empty_schedule():
    stats = weekly_stats([])

    assert stats["total_sessions"] == 0
    assert stats["total_busy_minutes"] == 0
    assert stats["free_days"] == 7
    assert busiest_days([]) == []


def test_analytics_after_course_move():
    courses = list(SAMPLE_COURSES)

    courses[0] = replace(
        courses[0],
        weekday=4,
        start=840,
        end=930
    )

    stats = weekly_stats(courses)

    assert stats["daily"][0]["busy_minutes"] == 270
    assert stats["daily"][4]["busy_minutes"] == 180
    assert stats["total_busy_minutes"] == 1140