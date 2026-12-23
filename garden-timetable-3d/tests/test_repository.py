from dataclasses import replace

import pytest

from core.storage import Settings, Timetable
from core.time_mapping import parse_time


def test_seed_order_and_weekends(tmp_path):
    store = Timetable(tmp_path / 'courses.json')
    assert [(c.code, c.start, c.end, c.species) for c in store.for_day(0)] == [
        ('CS 301', 540, 630, 'foxglove'),
        ('CS 305', 660, 780, 'cosmos'),
        ('CS 401', 840, 990, 'dahlia'),
    ]
    assert store.for_day(5) == store.for_day(6) == []
    for day in (-1, 7, True, '0'):
        with pytest.raises(ValueError):
            store.for_day(day)


def test_add_edit_delete_and_settings_survive_reopening(tmp_path):
    path = tmp_path / 'courses.json'
    store = Timetable(path)
    original = store.for_day(0)[0]
    added = store.save_course(replace(original, id=None, weekday=6, code='NEW 101'))
    updated = store.save_course(replace(added, name='Çiçek Tasarımı', start=580))
    store.delete_course(original.id)
    store.save_settings(Settings('Low', True))
    reopened = Timetable(path)
    assert reopened.for_day(6) == [updated]
    assert len(reopened.for_day(0)) == 2
    assert reopened.settings == Settings('Low', True)


def test_overlap_boundaries_and_shared_visual_identity(tmp_path):
    store = Timetable(tmp_path / 'courses.json')
    original = store.for_day(0)[0]
    draft = replace(original, id=None, start=629, end=660, color=(1, 2, 3), species='iris')
    assert store.overlaps(draft) == [original]
    assert not store.overlaps(replace(draft, start=630))
    saved = store.save_course(draft)
    assert store.overlaps(saved)[0].color == (1, 2, 3)
    assert store.overlaps(saved)[0].species == 'iris'


def test_invalid_change_preserves_file(tmp_path):
    path = tmp_path / 'courses.json'
    store = Timetable(path)
    original = path.read_bytes()
    with pytest.raises(ValueError):
        store.save_course(replace(store.for_day(0)[0], end=80))
    assert path.read_bytes() == original


@pytest.mark.parametrize('clock', ['3:00', '24:01', '11:60', '11-00', ' 11:00', '34:00'])
def test_rejects_invalid_clock(clock):
    with pytest.raises(ValueError):
        parse_time(clock)


def test_parses_day_boundaries():
    assert parse_time('00:00') == 0
    assert parse_time('13:42') == 822
    assert parse_time('24:00') == 1440
