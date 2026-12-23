# Course Timetable Planner

A Python desktop application for the *Programming with Python* course. Students can build a weekly timetable, check for overlaps and find breaks between classes. The planner runs locally and starts with an empty week.

**Development status** — Stages 1–6 cover the classic planner and interface work. Testing and integration (stage 7) are in progress. The final release (stage 8) is pending. Bloom is available through **Garden View** in the classic planner.

| Open | Starting point | Saved data |
| --- | --- | --- |
| Classic planner and Bloom | From the repository root, run `python gui.py` and choose **Garden View**. | One shared schedule. Save and load a JSON file from the table. |
| [Garden Timetable 3D](garden-timetable-3d/README.md) | Open `garden-timetable-3d/`, install its requirements and run its own `main.py`. | Separate versioned JSON file for courses and settings, plus a local SQLite invitation record. |

## Run the classic planner

Use a desktop installation of Python with Tk support. The classic application uses only the standard library and needs no external images, fonts, database server or pip packages. Development checks used Windows, Python 3.13 and Tk 8.6.

Clone the private repository using an account with access. If you already have a checkout, open the project root on the latest `main` branch.

```sh
git clone --branch main https://github.com/sevgicontu/python_final_project.git
cd python_final_project
```

| Task | Windows PowerShell | macOS Terminal |
| --- | --- | --- |
| Check Python | `python --version` | `python3 --version` |
| Check Tk support | `python -m tkinter` | `python3 -m tkinter` |
| Open the desktop application | `python gui.py` | `python3 gui.py` |
| Run the console demonstration | `python main.py` | `python3 main.py` |
| Test the classic planner and Bloom | `python -m unittest discover -s tests -v` | `python3 -m unittest discover -s tests -v` |

Close the Tk test window before launching the planner. If it fails to open, use a Python installation that includes Tcl/Tk. The console demonstration prints examples of valid courses, invalid inputs and conflicts. It does not open the desktop application.

## Try Bloom with a sample week

1. Launch `python gui.py`. In a fresh session choose **Load Timetable** and open [examples/bloom.json](examples/bloom.json). The file contains eight fictional sessions. Save existing work first if you already have a timetable open.
2. Set the table's **Day** filter to **Monday**, then choose **Garden View**. With **All** selected, Bloom opens on the current weekday. The garden shows the complete day, including courses hidden by a text search.
3. Walk with the arrow keys or click a stone. Hover over a large flower to read its course details. Click the flower to walk to it, press Enter to inspect the nearest class and press Esc to dismiss the details.
4. Use **+ Add course** to add a session. Try Monday from 16:30 to 17:00. Select **Plant course**, then **Classic view**. The table refreshes with its previous filters. Use **Clear Filters** to see every change.
5. Use **Save Timetable** in the classic view to save a personal copy. Both views use the same schedule and apply the same conflict rules.

| Weekly table | Bloom · Monday |
| --- | --- |
| ![Table with the eight example sessions](docs/classic.png) | ![Bloom showing the Database Systems flower and hours](docs/bloom.png) |

Bloom draws a curved path and a flower for each class in chronological order. Longer breaks get more space. The layout compresses long gaps and gives back-to-back classes a minimum separation. The same course code keeps its color. The header totals class time for the day and free time between 08:00 and 18:00.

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

## Explore Garden Timetable 3D

Use Python 3.13 with an OpenGL-capable desktop. From the repository root on Windows, run these commands in PowerShell.

```powershell
cd garden-timetable-3d
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --monday
```

Normal startup uses today's entrance. Use `--week` to open the weekly view. Walk with W/S, the arrow keys or the mouse wheel. Drag with the right mouse button to look around. Click a flower to open its course. Select **Picnic** to try the local two-role demo or **Settings** to adjust motion, text, graphics, sound and the companion animal.

| Night walk | Weekly schedule |
| --- | --- |
| ![Monday path with course flowers](garden-timetable-3d/docs/previews/monday.png) | ![Seven-day timetable with course blocks](garden-timetable-3d/docs/previews/weekly-compact.png) |

See the [3D setup and controls for Windows and macOS](garden-timetable-3d/README.md), [design and contribution notes](garden-timetable-3d/docs/KATKI.md) and [test report](garden-timetable-3d/docs/test_report.md). The detailed 3D guides are in Turkish. Run `python -m pytest -q` from the 3D directory with its virtual environment active.

## Architecture

The desktop form passes validated `Course` objects to a `TimetablePlanner`. The planner owns the in-memory list. The weekly table, Bloom and the free-time calculation read from that list.

| File | Responsibility |
| --- | --- |
| `course.py` | Validate course fields and normalize times with `datetime`. |
| `planner.py` | Add, edit and delete courses, detect conflicts, group the week and validate a replacement schedule. |
| `analytics.py` | Filter courses and calculate gaps within a daily time window. |
| `persistence.py` | Read and write JSON using `json`, `pathlib`, `tempfile` and `os.replace`. |
| `gui.py` | Provide the Tkinter/ttk form, weekly table, dialogs and file controls. |
| `bloom.py` | Draw Bloom with Tkinter, position course flowers and connect garden interactions to the planner. |
| `tests/test_bloom.py` | Check spacing, colors, switching views, adding a course and saving it through the table. |
| `main.py` | Demonstrate the scheduling rules in a terminal. |
| `garden-timetable-3d/` | Run the separate Ursina/Panda3D application with its own core, UI, assets and tests. |
| `tests/test_planner.py` | Exercise the model, planner, filtering, free time and file operations with `unittest`. |

## Contributions

| Contributor | Scope | Implementation and records |
| --- | --- | --- |
| **Sevgi Çontu** | Stages 1–3 · Course model, scheduling and first desktop interface | Set up the repository and initial documentation. Implemented course creation and listing, field validation, overlap detection, weekly grouping and sorting, and the console examples. Built the first Tkinter form, feedback dialogs and five-column table. See `3cfd260`, `0e0063e`, `82e4d03`, `a10f933` and `967bbf4`. |
| **Sıla Ezgi Çelebi** | Stages 4–6 · Extended management, analysis and interface improvements | Connected automatic table refresh, added confirmed deletion and conflict-aware editing, and implemented day filtering, name/code search and free-time analysis. Added the file dialogs. See `d675367`, `8570b82`, `ca2553b` and `c71b6f0`. Implemented JSON storage and validation before replacement in `0ca1a8d`. Integrated Bloom into the classic planner. |

**Shared work.** The initial implementation entered `main` through pull request #1 (`e686662`). The extensions build on the same course model and planner. The team still needs to review integration, run the joint acceptance checks and agree on the release scope.

### Garden Timetable design and implementation

Sıla Ezgi Çelebi developed the Garden Timetable concept and directed its product design, visual identity and interaction design. A course appears as a group of flowers, and the distance between groups communicates the length of a break. Bloom uses this idea for a daily walk. The 3D application extends it to an entire week.

| Application | Demonstrated behavior | Integration status |
| --- | --- | --- |
| Bloom · Tkinter | The garden and classic table share a planner. A course added in the garden appears in the table on return. | Integrated into `gui.py`. Both views use the same `TimetablePlanner` instance. |
| Garden Timetable · Ursina and Panda3D | A continuous seven-day path maps class duration to flower-bed length and breaks to walking distance. Selecting flowers opens course details. A weekly view links back to day entrances. | Standalone application in [garden-timetable-3d/](garden-timetable-3d/). Its JSON format differs from the classic planner's format. |

The 3D prototype also demonstrates shared availability using a fictional local profile. Sending an invitation records one person's consent. The other role must accept before a picnic appears. SQLite stores the invitation locally. There are no network accounts or cross-device invitations.

The 3D application uses its own course records. Keep its saves separate from classic and Bloom exports.

## Testing and release work

To run all 63 tests, install the 3D dependencies as described above. From the **repository root**, use the virtual environment created in `garden-timetable-3d/`.

| System | Full test suite |
| --- | --- |
| Windows PowerShell | `.\garden-timetable-3d\.venv\Scripts\python.exe -m pytest -q` |
| macOS Terminal | `./garden-timetable-3d/.venv/bin/python -m pytest -q` |

The full suite covers 11 classic planner and Bloom tests and 52 tests for Garden Timetable 3D. The view-switch test needs a graphical desktop and skips when Tk cannot open a window. The automated suite covers invalid input, weekly ordering, adjacent and overlapping classes, edits and deletion, combined filters, free-time boundaries, JSON round trips, rejected imports and failed writes. It uses temporary files and synthetic courses.

For a manual check, add a Monday class from 09:00 to 10:00, try an overlapping class, then add a class starting at 10:00. Save, delete one row and reload. Both accepted classes should reappear in order.

- **Stage 7 — Testing and integration.** Review the changes together, verify the graphical interface on target systems, and check the controls at small window sizes. Windows checks passed with the garden, save and load controls visible at 800 × 500.
- **Stage 8 — Final release.** Confirm the submission scope, verify a clean checkout and prepare the final report and demonstration.
- **Future options.** Automatic alternative schedules are not implemented. Bringing the 3D view into the classic application would require explicit conversion of day, time and course fields and a decision on how to handle overlapping courses.

## AI assistance

Sıla Ezgi Çelebi used ChatGPT and Codex for brainstorming, prototyping, code generation, debugging, design iteration, test preparation and documentation. This included exploring the garden interaction, connecting the existing Bloom prototype to the planner and investigating save/load behavior. During submission preparation, Codex reproduced the missing save/load methods on the development branch, checked the local implementation and prepared the regression tests. This disclosure covers the work reported by Sıla Ezgi Çelebi.
