"""Regression checks for the classic planner. All course data is synthetic."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from analytics import DAYS, filter_courses, find_free_slots
from course import Course
from planner import TimetablePlanner


def session(start="09:00", end="10:00", day="Monday", code="DEMO1"):
    return Course("Örnek Çalışma", code, day, start, end)


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.planner = TimetablePlanner()
        self.first = session()
        self.planner.add_course(self.first)

    def test_invalid_fields(self):
        valid = ["Demo", "D1", "Monday", "09:00", "10:00"]
        for index, value in [(0, " "), (1, ""), (2, "Funday"), (3, "25:00"),
                             (4, "09:00"), (4, "08:00")]:
            with self.subTest(index=index, value=value):
                args = valid.copy()
                args[index] = value
                with self.assertRaises(ValueError):
                    Course(*args)

    def test_week_is_ordered_and_includes_empty_days(self):
        earlier = session("08:00", "09:00")
        self.assertTrue(self.planner.add_course(earlier))
        week = self.planner.generate_timetable()
        self.assertEqual(tuple(week), DAYS)
        self.assertEqual(week["Monday"], [earlier, self.first])
        self.assertEqual(week["Sunday"], [])

    def test_conflicts_respect_days_and_boundaries(self):
        for start, end in [("08:30", "09:30"), ("09:15", "09:30"),
                           ("08:00", "11:00"), ("09:00", "10:00")]:
            with self.subTest(start=start, end=end):
                self.assertTrue(self.planner.has_conflict(session(start, end)))
        self.assertTrue(self.planner.add_course(session("10:00", "11:00")))
        self.assertTrue(self.planner.add_course(session(day="Tuesday")))

    def test_edits_and_deletion(self):
        renamed = session(code="NEW")
        self.assertTrue(self.planner.edit_course(self.first, renamed))
        other = session("10:00", "11:00")
        self.planner.add_course(other)
        self.assertFalse(self.planner.edit_course(renamed, session("09:30", "10:30")))
        self.assertEqual(self.planner.courses, [renamed, other])
        self.assertTrue(self.planner.delete_course(renamed))
        self.assertFalse(self.planner.delete_course(renamed))
        self.assertEqual(self.planner.courses, [other])

    def test_search_combines_day_with_name_or_code(self):
        courses = [self.first, session(day="Tuesday")]
        self.assertEqual(filter_courses(courses, "Monday", " demo1 "), [self.first])
        self.assertEqual(filter_courses(courses, query="ÖRNEK"), courses)
        self.assertEqual(filter_courses(courses, query="missing"), [])

    def test_free_slots_clip_classes_at_both_boundaries(self):
        courses = [session("11:00", "13:00"), session("07:00", "08:30"), self.first]
        self.assertEqual(find_free_slots(courses, "Monday", "08:00", "12:00"),
                         [("08:30", "09:00"), ("10:00", "11:00")])
        self.assertEqual(find_free_slots(courses, "Friday"), [("08:00", "18:00")])
        self.assertEqual(find_free_slots(courses, "Monday", "09:00", "10:00"), [])
        with self.assertRaises(ValueError):
            find_free_slots(courses, "Monday", "10:00", "09:00")

    def test_json_round_trip_replaces_previous_schedule(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "example.json"
            self.planner.save_courses(path)
            self.planner.add_course(session(day="Tuesday"))
            self.planner.load_courses(path)
            self.assertEqual([vars(c) for c in self.planner.courses], [vars(self.first)])

    def test_invalid_import_leaves_current_schedule_intact(self):
        item = vars(session(day="Tuesday"))
        invalid = ["{", "{}", "[null]", "[{}]", json.dumps([dict(item, code=3)]),
                   json.dumps([dict(item, end_time="06:00")]), json.dumps([item, item])]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "example.json"
            for payload in invalid:
                with self.subTest(payload=payload):
                    path.write_text(payload, encoding="utf-8")
                    with patch("builtins.print"), self.assertRaises(ValueError):
                        self.planner.load_courses(path)
                    self.assertEqual(self.planner.courses, [self.first])

    def test_failed_save_preserves_file_and_removes_temporary_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "example.json"
            path.write_bytes(b"[]")
            with patch("persistence.os.replace", side_effect=OSError("write denied")):
                with self.assertRaises(OSError):
                    self.planner.save_courses(path)
            self.assertEqual(path.read_bytes(), b"[]")
            self.assertEqual(list(path.parent.iterdir()), [path])
