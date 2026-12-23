import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import filedialog

from course import Course
from garden import GardenView
from planner import TimetablePlanner
from analytics import DAYS, filter_courses, find_free_slots, time_to_minutes


class TimetableGUI:
    def __init__(self, root):
        self.root = root
        self.planner = TimetablePlanner()

        self.root.title("Course Timetable Planner")
        self.root.geometry("1000x650")
        self.root.minsize(800, 500)
        self.root.configure(bg="#F4F6F9")

        title = tk.Label(
            self.root,
            text="Course Timetable Planner",
            font=("Segoe UI", 24, "bold"),
            bg="#F4F6F9",
            fg="#24364B"
        )
        title.pack(pady=(10, 2))

        subtitle = tk.Label(
            self.root,
            text="Organize your courses and plan your week.",
            font=("Segoe UI", 12),
            bg="#F4F6F9",
            fg="#64748B"
        )
        subtitle.pack(pady=(0, 5))

        form = ttk.LabelFrame(
            self.root,
            text="Add a New Course",
            padding=10
        )
        form.pack(fill="x", padx=20, pady=5)
        form.columnconfigure(1, weight=3)
        form.columnconfigure(3, weight=2)

        ttk.Label(form, text="Course Name:").grid(
            row=0, column=0, padx=8, pady=5, sticky="w"
        )
        self.name_entry = ttk.Entry(form, width=30)
        self.name_entry.grid(row=0, column=1, padx=8, sticky="ew")

        ttk.Label(form, text="Course Code:").grid(
            row=0, column=2, padx=8, pady=5, sticky="w"
        )
        self.code_entry = ttk.Entry(form, width=20)
        self.code_entry.grid(row=0, column=3, padx=8, sticky="ew")

        ttk.Label(form, text="Day:").grid(
            row=1, column=0, padx=8, pady=5, sticky="w"
        )

        self.day_entry = ttk.Combobox(
            form,
            values=[
                "Monday", "Tuesday", "Wednesday",
                "Thursday", "Friday", "Saturday", "Sunday"
            ],
            state="readonly",
            width=27
        )
        self.day_entry.grid(row=1, column=1, padx=8, sticky="ew")
        self.day_entry.set("Monday")

        ttk.Label(form, text="Start Time:").grid(
            row=2, column=0, padx=8, pady=5, sticky="w"
        )
        self.start_entry = ttk.Entry(form, width=30)
        self.start_entry.grid(row=2, column=1, padx=8, sticky="ew")

        ttk.Label(form, text="End Time:").grid(
            row=2, column=2, padx=8, pady=5, sticky="w"
        )
        self.end_entry = ttk.Entry(form, width=20)
        self.end_entry.grid(row=2, column=3, padx=8, sticky="ew")

        self.add_button = ttk.Button(
            form,
            text="Add Course",
            command=self.add_course
        )
        self.add_button.grid(
            row=3, column=0, columnspan=4, pady=(8, 2)
        )

        table_frame = ttk.LabelFrame(
            self.root,
            text="Weekly Course Timetable",
            padding=10
        )
        table_frame.pack(
            fill="both", expand=True, padx=20, pady=(5, 12)
        )

        filter_frame = ttk.Frame(table_frame)
        filter_frame.pack(fill="x", pady=(0, 10))

        self.filter_day = tk.StringVar(value="All")
        self.search_query = tk.StringVar()

        ttk.Label(filter_frame, text="Day:").pack(side="left")

        ttk.Combobox(
            filter_frame,
            textvariable=self.filter_day,
            values=("All",) + DAYS,
            state="readonly",
            width=12
        ).pack(side="left", padx=5)

        ttk.Label(
            filter_frame,
            text="Search:"
        ).pack(side="left", padx=(10, 0))

        ttk.Entry(
            filter_frame,
            textvariable=self.search_query,
            width=22
        ).pack(side="left", padx=5)

        ttk.Button(
            filter_frame,
            text="Clear Filters",
            command=self.clear_filters
        ).pack(side="left", padx=5)

        self.garden_button = ttk.Button(
            filter_frame, text="Garden View", command=self.open_garden
        )
        self.garden_button.pack(side="right", padx=5)

        columns = ("day", "code", "name", "start", "end")

        self.course_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        self.course_table.heading("day", text="Day")
        self.course_table.heading("code", text="Course Code")
        self.course_table.heading("name", text="Course Name")
        self.course_table.heading("start", text="Start Time")
        self.course_table.heading("end", text="End Time")

        self.course_table.column("day", width=100)
        self.course_table.column("code", width=100)
        self.course_table.column("name", width=250)
        self.course_table.column("start", width=90)
        self.course_table.column("end", width=90)

        action_frame = ttk.Frame(table_frame)
        action_frame.pack(side="bottom", fill="x", pady=(10, 0))

        self.delete_button = ttk.Button(
            action_frame,
            text="Delete Course",
            command=self.delete_course
        )
        self.delete_button.pack(side="left", padx=5)

        self.edit_button = ttk.Button(
            action_frame,
            text="Edit Course",
            command=self.edit_course
        )
        self.edit_button.pack(side="left", padx=5)

        self.save_button = ttk.Button(
            action_frame,
            text="Save Timetable",
            command=self.save_timetable
        )
        self.save_button.pack(side="left", padx=5)

        self.load_button = ttk.Button(
            action_frame,
            text="Load Timetable",
            command=self.load_timetable
        )
        self.load_button.pack(side="left", padx=5)

        ttk.Button(
            action_frame,
            text="Free Time",
            command=self.show_free_time
        ).pack(side="left", padx=5)

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.course_table.yview
        )
        scrollbar.pack(side="right", fill="y")
        self.course_table.configure(yscrollcommand=scrollbar.set)
        self.course_table.pack(fill="both", expand=True)

        self.filter_day.trace_add("write", self.on_filter_change)
        self.search_query.trace_add("write", self.on_filter_change)

    def open_garden(self):
        """Use the same planner and preserve table filters on return."""
        def return_to_table():
            self.root.deiconify()
            self.refresh_timetable()
            self.garden_button.focus_set()

        garden = GardenView(self.root, self.planner, on_close=return_to_table)
        if self.filter_day.get() in DAYS:
            garden.change_day(self.filter_day.get())
        self.root.withdraw()
        return garden

    def add_course(self):
        name = self.name_entry.get()
        code = self.code_entry.get()
        day = self.day_entry.get()
        start_time = self.start_entry.get()
        end_time = self.end_entry.get()

        try:
            course = Course(name, code, day, start_time, end_time)

            if self.planner.add_course(course):
                self.refresh_timetable()

                messagebox.showinfo(
                    "Success",
                    "Course added successfully!"
                )

                self.name_entry.delete(0, tk.END)
                self.code_entry.delete(0, tk.END)
                self.start_entry.delete(0, tk.END)
                self.end_entry.delete(0, tk.END)

            else:
                messagebox.showwarning(
                    "Schedule Conflict",
                    "This course overlaps with an existing course."
                )

        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))

    def refresh_timetable(self):
        for item in self.course_table.get_children():
            self.course_table.delete(item)

        timetable = self.planner.generate_timetable()

        for day, courses in timetable.items():
            for course in filter_courses(
                courses,
                self.filter_day.get(),
                self.search_query.get()
            ):
                self.course_table.insert(
                    "", "end",
                    values=(
                        day,
                        course.code,
                        course.name,
                        course.start_time,
                        course.end_time
                    )
                )

    def delete_course(self):
        selected = self.course_table.selection()

        if len(selected) != 1:
            messagebox.showwarning(
                "Selection Required",
                "Please select one course to delete."
            )
            return

        day = self.course_table.set(selected[0], "day")
        start = self.course_table.set(selected[0], "start")

        for course in self.planner.courses:
            if course.day == day and course.start_time == start:
                confirm = messagebox.askyesno(
                    "Confirm Deletion",
                    f"Are you sure you want to delete {course.name}?"
                )

                if confirm:
                    if self.planner.delete_course(course):
                        self.refresh_timetable()
                        messagebox.showinfo(
                            "Success",
                            "Course deleted successfully!"
                        )

                return

    def edit_course(self):
        selected = self.course_table.selection()

        if len(selected) != 1:
            messagebox.showwarning(
                "Selection Required",
                "Please select one course to edit."
            )
            return

        day = self.course_table.set(selected[0], "day")
        start = self.course_table.set(selected[0], "start")

        old_course = next(
            (course for course in self.planner.courses
             if course.day == day and course.start_time == start),
            None
        )

        if old_course is None:
            return

        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Course")
        edit_window.geometry("400x320")
        edit_window.transient(self.root)
        edit_window.grab_set()

        fields = [
            ("Course Name", old_course.name),
            ("Course Code", old_course.code),
            ("Day", old_course.day),
            ("Start Time", old_course.start_time),
            ("End Time", old_course.end_time)
        ]

        entries = {}

        for i, (label, value) in enumerate(fields):
            ttk.Label(edit_window, text=label).grid(
                row=i, column=0, padx=15, pady=10
            )

            if label == "Day":
                entry = ttk.Combobox(
                    edit_window,
                    values=[
                        "Monday", "Tuesday", "Wednesday",
                        "Thursday", "Friday", "Saturday", "Sunday"
                    ],
                    state="readonly"
                )
                entry.set(value)
            else:
                entry = ttk.Entry(edit_window)
                entry.insert(0, value)

            entry.grid(row=i, column=1, padx=10)
            entries[label] = entry

        def save_changes():
            try:
                new_course = Course(
                    entries["Course Name"].get(),
                    entries["Course Code"].get(),
                    entries["Day"].get(),
                    entries["Start Time"].get(),
                    entries["End Time"].get()
                )

                if self.planner.edit_course(old_course, new_course):
                    self.refresh_timetable()
                    edit_window.destroy()
                    messagebox.showinfo(
                        "Success",
                        "Course updated successfully!"
                    )
                else:
                    messagebox.showwarning(
                        "Schedule Conflict",
                        "This course overlaps with an existing course.",
                        parent=edit_window
                    )

            except ValueError as error:
                messagebox.showerror(
                    "Invalid Input",
                    str(error),
                    parent=edit_window
                )

        ttk.Button(
            edit_window,
            text="Save Changes",
            command=save_changes
        ).grid(row=5, column=0, padx=10, pady=15)

        ttk.Button(
            edit_window,
            text="Cancel",
            command=edit_window.destroy
        ).grid(row=5, column=1, padx=10, pady=15)

    def save_timetable(self):
        filename = filedialog.asksaveasfilename(
            title="Save Timetable",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")],
            initialfile="timetable.json"
        )

        if not filename:
            return

        try:
            self.planner.save_courses(filename)

            messagebox.showinfo(
                "Success",
                "Timetable saved successfully!"
            )

        except (OSError, ValueError) as error:
            messagebox.showerror(
                "Save Error",
                str(error)
            )

    def load_timetable(self):
        filename = filedialog.askopenfilename(
            title="Load Timetable",
            filetypes=[("JSON Files", "*.json")]
        )

        if not filename:
            return

        if self.planner.courses:
            confirm = messagebox.askyesno(
                "Confirm Load",
                "Loading will replace the current timetable. "
                "Unsaved changes may be lost. Continue?"
            )

            if not confirm:
                return

        try:
            self.planner.load_courses(filename)

        except (OSError, ValueError) as error:
            messagebox.showerror("Load Error", str(error))
            return

        self.refresh_timetable()

        messagebox.showinfo(
            "Success",
            "Timetable loaded successfully!"
        )

    def on_filter_change(self, *args):
        self.refresh_timetable()

    def clear_filters(self):
        self.filter_day.set("All")
        self.search_query.set("")

    def show_free_time(self):
        window = tk.Toplevel(self.root)
        window.title("Free Time Analysis")
        window.geometry("420x360")
        window.transient(self.root)
        window.grab_set()

        form = ttk.Frame(window, padding=15)
        form.pack(fill="x")

        selected_day = self.filter_day.get()

        day = tk.StringVar(value=(
            self.day_entry.get()
            if selected_day == "All"
            else selected_day
        ))

        start = tk.StringVar(value="08:00")
        end = tk.StringVar(value="18:00")

        ttk.Label(
            form,
            text="Day:"
        ).grid(row=0, column=0, sticky="w")

        ttk.Combobox(
            form,
            textvariable=day,
            values=DAYS,
            state="readonly"
        ).grid(row=0, column=1, padx=10, pady=5)

        ttk.Label(
            form,
            text="Start Time:"
        ).grid(row=1, column=0, sticky="w")

        ttk.Entry(
            form,
            textvariable=start
        ).grid(row=1, column=1, pady=5)

        ttk.Label(
            form,
            text="End Time:"
        ).grid(row=2, column=0, sticky="w")

        ttk.Entry(
            form,
            textvariable=end
        ).grid(row=2, column=1, pady=5)

        result = tk.StringVar()
        output = tk.Listbox(window, height=7)

        def calculate():
            output.delete(0, tk.END)
            result.set("")

            try:
                slots = find_free_slots(
                    self.planner.courses,
                    day.get(),
                    start.get(),
                    end.get()
                )

            except ValueError as error:
                messagebox.showerror(
                    "Invalid Input",
                    str(error),
                    parent=window
                )
                return

            total = sum(
                time_to_minutes(b) - time_to_minutes(a)
                for a, b in slots
            )

            for a, b in slots:
                output.insert(tk.END, f"{a} - {b}")

            if not slots:
                output.insert(tk.END, "No free time available.")

            result.set(
                f"Total free time: {total // 60} h {total % 60} min"
            )

        ttk.Button(
            form,
            text="Calculate",
            command=calculate
        ).grid(row=3, column=0, columnspan=2, pady=10)

        ttk.Label(
            window,
            textvariable=result
        ).pack(pady=5)

        output.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        calculate()


if __name__ == "__main__":
    root = tk.Tk()
    app = TimetableGUI(root)
    root.mainloop()