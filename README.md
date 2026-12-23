# Course Timetable Planner

A Python desktop application for the *Programming with Python* course. Students can build a weekly timetable, check for overlaps and find breaks between classes. The planner runs locally and starts with an empty week.

**Development status** — Stages 1–6 cover the classic planner and interface work. Testing and integration (stage 7) are in progress. The final release (stage 8) is pending. The garden prototypes described below are separate from this checkout.

## Run the classic planner

Use a desktop installation of Python with Tk support. The classic application uses only the standard library and needs no external images, fonts, database server or pip packages. Development checks used Windows, Python 3.13 and Tk 8.6.

With access to the private repository, clone the development branch once. If you already have a checkout, open its root directory instead.

```sh
git clone --branch ezgi-development https://github.com/sevgicontu/python_final_project.git
cd python_final_project
```

| Task | Windows PowerShell | macOS Terminal |
| --- | --- | --- |
| Check Python | `python --version` | `python3 --version` |
| Check Tk support | `python -m tkinter` | `python3 -m tkinter` |
| Open the desktop application | `python gui.py` | `python3 gui.py` |
| Run the console demonstration | `python main.py` | `python3 main.py` |
| Run automated checks | `python -m unittest discover -s tests -v` | `python3 -m unittest discover -s tests -v` |

Close the Tk test window before launching the planner. If it fails to open, use a Python installation that includes Tcl/Tk. The console demonstration prints examples of valid courses, invalid inputs and conflicts. It does not open the desktop application.

## Plan a week

1. Enter a name, course code, weekday and same-day start and end times in 24-hour `HH:MM` format. Select **Add Course**.
2. The table groups classes by weekday and orders them by start time. A class ending at 10:00 can be followed by one starting at 10:00. Overlapping classes on the same day are rejected.
3. Select one row to edit or delete it. An edit that creates a conflict leaves the original course intact. Deletion requires confirmation.
4. Filter by day or search for part of a name or code. **Clear Filters** restores the full table.
5. Open **Free Time**, choose a day and set a time range. The default is 08:00–18:00. The calculation includes all courses on that day, even those hidden by a search.

For example, with classes from 09:00 to 10:00 and 11:30 to 12:00, a search from 09:00 to 12:00 returns one 90-minute break.

### Save and restore

**Save Timetable** writes the whole schedule as a UTF-8 JSON list. Each record contains `name`, `code`, `day`, `start_time` and `end_time`. The planner writes a temporary file before replacing the destination.

**Load Timetable** replaces the current schedule after validation. The app requests confirmation if the current week contains courses. A malformed file, invalid course or scheduling conflict leaves the current week unchanged.

Save before closing the application. There is no autosave. Keep personal exports outside the repository or in the ignored `local-data/` directory. Use fictional examples for demonstrations and tests.

## Architecture

The desktop form passes validated `Course` objects to a `TimetablePlanner`. The planner owns the in-memory list. Both the weekly table and the availability calculation read from that list.

| File | Responsibility |
| --- | --- |
| `course.py` | Validate course fields and normalize times with `datetime`. |
| `planner.py` | Add, edit and delete courses, detect conflicts, group the week and validate a replacement schedule. |
| `analytics.py` | Filter courses and calculate gaps within a daily time window. |
| `persistence.py` | Read and write JSON using `json`, `pathlib`, `tempfile` and `os.replace`. |
| `gui.py` | Provide the Tkinter/ttk form, weekly table, dialogs and file controls. |
| `main.py` | Demonstrate the scheduling rules in a terminal. |
| `tests/test_planner.py` | Exercise the model, planner, filtering, free time and file operations with `unittest`. |

## Contributions

The project handover and Git history distinguish the original timetable from later extensions. The table distinguishes the save/load controls from the underlying file operations.

| Contributor | Scope | Implementation and records |
| --- | --- | --- |
| **Sevgi Çontu** | Stages 1–3 · Course model, scheduling and first desktop interface | Set up the repository and initial documentation. Implemented course creation and listing, field validation, overlap detection, weekly grouping and sorting, and the console examples. Built the first Tkinter form, feedback dialogs and five-column table. See `3cfd260`, `0e0063e`, `82e4d03`, `a10f933` and `967bbf4`. |
| **Sıla Ezgi Çelebi** | Stages 4–6 · Extended management, analysis and interface improvements | Connected automatic table refresh, added confirmed deletion and conflict-aware editing, and implemented day filtering, name/code search and free-time analysis. Added the file dialogs. See `d675367`, `8570b82`, `ca2553b` and `c71b6f0`. Implemented JSON storage and validation before replacement in the accompanying persistence changes. |

**Shared work.** The initial implementation entered `main` through pull request #1 (`e686662`). The extensions build on the same course model and planner. The team still needs to review integration, run the joint acceptance checks and agree on the release scope.

### Garden Timetable design and prototypes

Sıla Ezgi Çelebi developed the Garden Timetable concept and directed its product design, visual identity and interaction design. A course appears as a group of flowers, and the distance between groups communicates the length of a break. Two local prototypes explore this idea.

| Prototype | Demonstrated behavior | Integration status |
| --- | --- | --- |
| Bloom · Tkinter | The garden and classic table share a planner. A course added in the garden appears in the table on return. | Verified in a separate test build. This branch does not include the view switch. |
| Garden Timetable · Ursina and Panda3D | A continuous seven-day path maps class duration to flower-bed length and breaks to walking distance. Selecting flowers opens course details. A weekly view links back to day entrances. | Standalone application with its own data model, assets and tests. Its JSON format differs from the classic planner's format. |

The 3D prototype also demonstrates shared availability using a fictional local profile. Sending an invitation records one person's consent. The other role must accept before a picnic appears. SQLite stores the invitation locally. There are no network accounts or cross-device invitations.

Prototype checks covered time mapping, day boundaries, saved settings and invitation states. These checks do not establish that the 3D application is integrated with the classic planner.

## Testing and release work

The automated suite covers invalid input, weekly ordering, adjacent and overlapping classes, edits and deletion, combined filters, free-time boundaries, JSON round trips, rejected imports and failed writes. It uses temporary files and synthetic courses.

For a manual check, add a Monday class from 09:00 to 10:00, try an overlapping class, then add a class starting at 10:00. Save, delete one row and reload. Both accepted classes should reappear in order.

- **Stage 7 — Testing and integration.** Review the changes together, verify the graphical interface on target systems, and check the controls at small window sizes. On the tested Windows setup, the save control disappeared at 800 × 500. Enlarge the window to restore it.
- **Stage 8 — Final release.** Confirm the submission scope, verify a clean checkout and prepare the final report and demonstration.
- **Future options.** Automatic alternative schedules are not implemented. Bringing the 3D view into the classic application would require explicit conversion of day, time and course fields and a decision on how to handle overlapping courses.

## AI assistance

Sıla Ezgi Çelebi used ChatGPT and Codex for brainstorming, prototyping, code generation, debugging, design iteration, test preparation and documentation. This included exploring the garden interaction, comparing implementations and investigating save/load behavior. During submission preparation, Codex reproduced the missing save/load methods on the development branch, checked the local implementation and prepared the regression tests. This disclosure covers the work reported by Sıla Ezgi Çelebi.
