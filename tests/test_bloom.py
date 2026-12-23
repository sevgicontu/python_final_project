"""Exercise the user path from the classic timetable to Bloom and back."""
from pathlib import Path
import tempfile
import tkinter as tk
from tkinter import ttk
import unittest
from unittest.mock import patch

from garden import GardenView, course_color, course_positions
from gui import TimetableGUI
from planner import TimetablePlanner


EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "bloom.json"


class BloomTests(unittest.TestCase):
    def setUp(self):
        self.planner = TimetablePlanner()
        self.planner.load_courses(EXAMPLE)

    def test_flowers_follow_break_lengths_and_course_codes(self):
        week = self.planner.generate_timetable()
        self.assertEqual(course_positions(week["Sunday"]), [])
        self.assertEqual(course_positions(week["Friday"]), [0.5])
        first, middle, last = course_positions(week["Monday"])
        self.assertGreater(middle - first, 0)
        self.assertGreater(last - middle, middle - first)
        self.assertEqual(course_color(week["Monday"][0]), course_color(week["Friday"][0]))

    def test_garden_and_table_share_courses_across_save_and_load(self):
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"A Tk display is required for the view switch: {error}")
        self.addCleanup(root.destroy)
        app = TimetableGUI(root)
        app.planner.load_courses(EXAMPLE)
        app.filter_day.set("Monday")
        root.geometry("800x500")
        root.update()
        for widget in (app.garden_button, app.save_button, app.load_button):
            self.assertTrue(widget.winfo_ismapped())
        self.assertEqual(len(app.course_table.get_children()), 3)
        app.garden_button.invoke()
        root.update()
        garden = next(w for w in root.winfo_children() if isinstance(w, GardenView))
        self.assertIs(garden.planner, app.planner)
        self.assertEqual(garden.day, "Monday")
        garden.draw()
        self.assertEqual(len(garden.stops), 3)
        garden.add_course()
        dialog = next(w for w in garden.winfo_children() if isinstance(w, tk.Toplevel))
        entries = [w for w in dialog.winfo_children() if isinstance(w, ttk.Entry)]
        for field, value in zip(entries, ("Art", "ART101", "Monday", "16:30", "17:00")):
            field.delete(0, tk.END)
            field.insert(0, value)
        next(w for w in dialog.winfo_children() if isinstance(w, tk.Button)).invoke()
        self.assertEqual(len(garden.stops), 4)
        garden.close()
        root.update()
        self.assertEqual(app.filter_day.get(), "Monday")
        self.assertEqual(len(app.course_table.get_children()), 4)
        with tempfile.TemporaryDirectory() as folder, patch("gui.messagebox"), patch("gui.filedialog") as files:
            path = Path(folder) / "week.json"
            files.asksaveasfilename.return_value = str(path)
            files.askopenfilename.return_value = str(path)
            app.save_button.invoke()
            app.planner.courses.clear()
            app.refresh_timetable()
            app.load_button.invoke()
            rows = app.course_table.get_children()
            self.assertEqual(app.course_table.set(rows[-1], "code"), "ART101")
            self.assertEqual(len(app.planner.courses), len(self.planner.courses) + 1)
