def merge_intervals(intervals):
    """Merge overlapping time intervals."""

    merged = []

    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            old_start, old_end = merged[-1]
            merged[-1] = (old_start, max(old_end, end))
        else:
            merged.append((start, end))

    return merged


def daily_stats(courses, day):
    """Calculate daily timetable statistics."""

    daily_courses = [
        course for course in courses
        if course.weekday == day
    ]

    intervals = merge_intervals([
        (course.start, course.end)
        for course in daily_courses
    ])

    busy_minutes = sum(
        end - start for start, end in intervals
    )

    breaks = [
        intervals[i + 1][0] - intervals[i][1]
        for i in range(len(intervals) - 1)
    ]

    return {
        "day": day,
        "sessions": len(daily_courses),
        "busy_minutes": busy_minutes,
        "break_minutes": sum(breaks),
        "longest_break": max(breaks, default=0)
    }


def weekly_stats(courses):
    """Calculate weekly timetable statistics."""

    daily = [
        daily_stats(courses, day)
        for day in range(7)
    ]

    return {
        "daily": daily,
        "total_sessions": sum(
            day["sessions"] for day in daily
        ),
        "total_busy_minutes": sum(
            day["busy_minutes"] for day in daily
        ),
        "total_break_minutes": sum(
            day["break_minutes"] for day in daily
        ),
        "free_days": sum(
            day["sessions"] == 0 for day in daily
        ),
        "longest_break": max(
            day["longest_break"] for day in daily
        )
    }



def find_free_slots(courses, day, minimum=30,
                    start=480, end=1080):
    """Find available time slots of a minimum duration."""

    if not 0 <= day <= 6:
        raise ValueError("Invalid weekday.")

    if not 0 <= start < end <= 1440:
        raise ValueError("Invalid time range.")

    if minimum <= 0:
        raise ValueError("Invalid minimum duration.")

    intervals = merge_intervals([
        (max(course.start, start), min(course.end, end))
        for course in courses
        if course.weekday == day
        and course.start < end
        and course.end > start
    ])

    free_slots = []
    current = start

    for busy_start, busy_end in intervals:

        if busy_start - current >= minimum:
            free_slots.append((current, busy_start))

        current = max(current, busy_end)

    if end - current >= minimum:
        free_slots.append((current, end))

    return free_slots


def course_distribution(courses):
    """Group scheduled class time by course code."""

    distribution = {}

    for course in courses:
        key = course.code.strip().casefold()

        if key not in distribution:
            distribution[key] = {
                "code": course.code,
                "name": course.name,
                "sessions": 0,
                "minutes": 0
            }

        distribution[key]["sessions"] += 1
        distribution[key]["minutes"] += (
            course.end - course.start
        )

    return sorted(
        distribution.values(),
        key=lambda item: item["minutes"],
        reverse=True
    )



def workload_heatmap(courses, start_hour=8, end_hour=18):
    """Calculate occupied minutes in each hour of the week."""

    if not 0 <= start_hour < end_hour <= 24:
        raise ValueError("Invalid hour range.")

    heatmap = []

    for day in range(7):

        intervals = merge_intervals([
            (course.start, course.end)
            for course in courses
            if course.weekday == day
        ])

        daily_load = []

        for hour in range(start_hour, end_hour):

            start = hour * 60
            end = start + 60

            occupied = sum(
                max(0, min(busy_end, end)
                    - max(busy_start, start))
                for busy_start, busy_end in intervals
            )

            daily_load.append(occupied)

        heatmap.append(daily_load)

    return heatmap


def busiest_days(courses):
    """Find the weekdays with the highest workload."""

    daily = weekly_stats(courses)["daily"]

    maximum = max(
        day["busy_minutes"] for day in daily
    )

    if maximum == 0:
        return []

    return [
        day for day in daily
        if day["busy_minutes"] == maximum
    ]