import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

from course import Course
from planner import TimetablePlanner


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
        title.pack(pady=(25, 5))

        subtitle = tk.Label(
            self.root,
            text="Organize your courses and plan your week.",
            font=("Segoe UI", 12),
            bg="#F4F6F9",
            fg="#64748B"
        )
        subtitle.pack(pady=(0, 20))

        form = ttk.LabelFrame(
            self.root,
            text="Add a New Course",
            padding=20
        )
        form.pack(fill="x", padx=30, pady=10)

        ttk.Label(form, text="Course Name:").grid(
            row=0, column=0, padx=10, pady=10, sticky="w"
        )
        self.name_entry = ttk.Entry(form, width=30)
        self.name_entry.grid(row=0, column=1, padx=10)

        ttk.Label(form, text="Course Code:").grid(
            row=0, column=2, padx=10, pady=10, sticky="w"
        )
        self.code_entry = ttk.Entry(form, width=20)
        self.code_entry.grid(row=0, column=3, padx=10)

        ttk.Label(form, text="Day:").grid(
            row=1, column=0, padx=10, pady=10, sticky="w"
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
        self.day_entry.grid(row=1, column=1, padx=10)
        self.day_entry.set("Monday")

        ttk.Label(form, text="Start Time:").grid(
            row=2, column=0, padx=10, pady=10, sticky="w"
        )
        self.start_entry = ttk.Entry(form, width=30)
        self.start_entry.grid(row=2, column=1, padx=10)

        ttk.Label(form, text="End Time:").grid(
            row=2, column=2, padx=10, pady=10, sticky="w"
        )
        self.end_entry = ttk.Entry(form, width=20)
        self.end_entry.grid(row=2, column=3, padx=10)

        self.add_button = ttk.Button(
            form,
            text="Add Course",
            command=self.add_course
        )
        self.add_button.grid(
            row=3, column=0, columnspan=4, pady=15
        )

        table_frame = ttk.LabelFrame(
            self.root,
            text="Weekly Course Timetable",
            padding=15
        )
        table_frame.pack(
            fill="both", expand=True, padx=30, pady=15
        )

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

        self.delete_button = ttk.Button(
            table_frame,
            text="Delete Course",
            command=self.delete_course
        )
        self.delete_button.pack(side="bottom", pady=10)
        self.edit_button = ttk.Button(
            table_frame,
            text="Edit Course",
            command=self.edit_course
        )
        self.edit_button.pack(side="bottom", pady=5)
        self.course_table.pack(fill="both", expand=True)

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
            for course in courses:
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
if __name__ == "__main__":
    root = tk.Tk()
    app = TimetableGUI(root)
    root.mainloop()