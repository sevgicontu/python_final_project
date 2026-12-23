from datetime import date, timedelta
from dataclasses import replace
import pytest

from core.sample import SAMPLE_COURSES
from core.time_mapping import UNITS_PER_MINUTE, PATH_START
from core.week_path import WeekPath, opening_day, EXIT, QUIET_WALK


@pytest.mark.parametrize('day',range(7))
def test_today_jump_and_reversible_boundary(day):
    week = WeekPath(SAMPLE_COURSES)
    now = date(2026,12,21)+timedelta(days=day)
    s = week.entry(opening_day(today=now))
    assert s == week.sections[day].start
    assert week.section_at(s).day == day
    assert week.section_at(s+.001).day == day
    assert week.section_at(s-.001).day == max(0,day-1)
    assert opening_day(True,now) == 0
    assert week.sections[day].end == (week.entry(day+1) if day<6 else week.length)


def test_ratio_and_short_transition():
    week = WeekPath(SAMPLE_COURSES)
    assert opening_day() == date.today().weekday()
    for part in week.sections:
        if not part.beds:
            assert part.length == pytest.approx(QUIET_WALK + EXIT)
            continue
        assert part.beds[0].start == pytest.approx(part.start+PATH_START)
        for bed in part.beds:
            assert bed.length == pytest.approx((bed.course.end-bed.course.start)*UNITS_PER_MINUTE)
        for a,b in zip(part.beds,part.beds[1:]):
            assert b.start-a.end == pytest.approx((b.course.start-a.course.end)*UNITS_PER_MINUTE)
        assert part.end - max(b.end for b in part.beds) == pytest.approx(EXIT)
    for bad in [True,-1,7]:
        with pytest.raises(ValueError):
            week.entry(bad)


def test_full_week_overlaps_and_long_days():
    week = WeekPath(replace(SAMPLE_COURSES[0],id=i,weekday=d,start=0,end=1440)
                    for d in range(7) for i in range(4))
    for part in week.sections:
        assert len({(b.side,b.lane) for b in part.beds}) == 4
        assert len({b.start for b in part.beds}) == 1
        assert part.picnic > part.beds[0].end
    assert week.section_at(week.length).day == 6
