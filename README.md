# Course Timetable Planner

**Course:** Programming with Python

**Project Level:** Intermediate

**Group Size:** 2

## Project Team

| Student Name | Student ID | GitHub Username |
| --- | --- | --- |
| Sevgi Çontu | 240201008 | [sevgicontu](https://github.com/sevgicontu) |
| Sıla Ezgi Çelebi | 240201062 | [miydi](https://github.com/miydi) |

## Project Description

A Python desktop application for the *Programming with Python* course. Students can build a weekly timetable, check for overlaps and find breaks between classes. The planner runs locally and starts with an empty week.

**Development status** — The core timetable planner,
course management features, JSON persistence, Bloom
visualization and standalone 3D garden have been implemented.
Interactive drag-and-drop scheduling and the Weekly Analytics
Dashboard have also been developed and tested on the
`sevgi-development` branch. Final integration, review and
submission preparation are in progress.

| Open | Starting point | Saved data |
| --- | --- | --- |
| Classic planner and Bloom | From the repository root, run `python gui.py` and choose **Garden View**. | One shared schedule. Save and load a JSON file from the table. |
| [Garden Timetable 3D](garden-timetable-3d/README.md) | Open `garden-timetable-3d/`, install its requirements and run its own `main.py`. | Separate versioned JSON file for courses and settings, plus a local SQLite invitation record. |

## Run the classic planner

Use a desktop installation of Python with Tk support. The classic application uses only the standard library and needs no external images, fonts, database server or pip packages. Development checks used Windows, Python 3.13 and Tk 8.6.

Clone the public GitHub repository using the commands below.
If you already have a local checkout, open the project root
on the latest `main` branch.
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
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --monday
```

Normal startup uses today's entrance. Use `--week` to open the weekly view. Walk with W/S, the arrow keys or the mouse wheel. Drag with the right mouse button to look around. Click a flower to open its course. Select **Picnic** to try the local two-role demo or **Settings** to adjust motion, text, graphics, sound and the companion animal.

| Night walk | Weekly schedule |
| --- | --- |
| ![Monday path with course flowers](garden-timetable-3d/docs/previews/monday.png) | ![Seven-day timetable with course blocks](garden-timetable-3d/docs/previews/weekly-compact.png) |

See the [3D setup and controls for Windows and macOS](garden-timetable-3d/README.md), [design and contribution notes](garden-timetable-3d/docs/KATKI.md) and [test report](garden-timetable-3d/docs/test_report.md). The detailed 3D guides are in Turkish. Run `python -m pytest -q` from the 3D directory with its virtual environment active.

### Using Interactive Scheduling and Weekly Analytics
Until final integration is completed, users who wish to
test these features should switch to the
`sevgi-development` branch before following the
3D garden setup instructions.

    git switch sevgi-development
After installing the 3D garden requirements, open the
weekly timetable from the `garden-timetable-3d` directory
using Windows PowerShell:

    .\.venv\Scripts\python.exe main.py --week

To reschedule a course, click and hold its course card,
drag it to the desired day and time, and release it.

Green feedback indicates a valid placement, while red
feedback indicates an invalid placement. Press Escape
to cancel an active drag operation.

Select the Analytics button to open Weekly Insights.
The dashboard provides four sections:

- Overview
- Heatmap
- Distribution
- Free time

These features are available in the development version
on the `sevgi-development` branch pending final integration.

## Core Timetable Planning System

The project was initially developed as a modular Python
application for organizing weekly university course schedules.
The main objective was to provide a reliable scheduling system
before introducing advanced graphical features.

### Course Model and Data Validation

The `Course` class represents an individual course session,
including its name, code, day, start time and end time.

Input validation ensures that course information is valid
before it is added to the timetable.

### Timetable Management and Conflict Detection

The `TimetablePlanner` class manages course records and
provides the fundamental scheduling operations.

Its main responsibilities include:

- Adding and listing courses.
- Detecting overlapping course sessions.
- Preventing conflicting courses from being added.
- Grouping courses by weekday.
- Sorting courses chronologically.
- Generating an organized weekly timetable.

### Initial Desktop Interface

The first graphical user interface was developed using Tkinter
to make the scheduling system accessible without requiring
command-line interaction.

The initial interface included:

- A course entry form.
- Weekday selection.
- Start and end time inputs.
- A structured weekly timetable.
- Input validation and feedback dialogs.
- Conflict notification messages.

### Design Decisions

The course model, scheduling logic and graphical interface
were separated into different Python modules to improve
maintainability, readability and testability.

This modular structure allows scheduling operations to be
tested independently from the user interface.

The initial implementation established the foundation for
subsequent course management features, data persistence
and garden-inspired visual interfaces.

## Interactive Drag-and-Drop Scheduling

The weekly garden timetable was extended with an interactive
drag-and-drop system that allows users to move course sessions
directly on the weekly calendar.

This feature provides a more flexible and intuitive way to
plan and evaluate alternative weekly schedules while preserving
the existing garden-themed interface.

### Main Features

- Moving course cards between different weekdays.
- Rescheduling courses within the weekly calendar.
- Automatic alignment to 15-minute time intervals.
- Preservation of the original course duration.
- Real-time conflict detection during dragging.
- Green visual feedback for valid placements.
- Red visual feedback for conflicting or invalid placements.
- Automatic rejection of invalid moves.
- Drag cancellation using the Escape key.
- Automatic saving of successful schedule changes.
- Synchronization with the 3D garden visualization.

### Algorithm and Implementation

The drag-and-drop logic is implemented separately from the
graphical interface in `core/drag_drop.py`.

The scheduling process follows these steps:

1. Identify the selected course session.
2. Convert the cursor position into a target weekday and time.
3. Snap the proposed start time to a 15-minute interval.
4. Calculate the new end time while preserving course duration.
5. Validate the proposed course placement.
6. Check for overlapping sessions.
7. Display visual feedback according to the validation result.
8. Apply and save the change only if the placement is valid.

The original course record remains unchanged during the
preview stage. Invalid placements are rejected without
modifying the existing timetable.

### Design Decisions

Scheduling validation was separated from mouse interaction
and graphical rendering to improve modularity and allow
independent unit testing.

The existing course model, storage system and garden
visualization were reused instead of creating a separate
scheduling system.

The feature is intended for planning and evaluating
alternative schedules. It does not modify official university
course schedules or determine instructor availability.

### Testing

Six unit tests were implemented in `tests/test_drag_drop.py`
to verify:

- Time snapping.
- Valid course movement.
- Preservation of the original course record.
- Conflict detection.
- Invalid weekday rejection.
- Invalid time rejection.

Manual interface testing also confirmed successful course
movement, visual conflict feedback, drag cancellation,
persistent storage and synchronization with the garden view.

## Weekly Analytics Dashboard

The Weekly Analytics Dashboard, presented as Weekly Insights
in the application, extends the timetable planner with
interactive statistical analysis and data visualization.

The dashboard helps students understand their weekly academic
workload, identify busy periods and discover available time
without modifying their existing course schedules.

It can be accessed through the Analytics button in the
Weekly Garden interface.

### 1. Weekly Overview

The Overview section provides a general summary of the
weekly schedule.

It includes:

- Total weekly occupied class time.
- Total number of scheduled class sessions.
- Total break time between classes.
- Number of completely free days.
- Daily workload visualization using horizontal bar charts.
- Identification of the busiest day or days.
- Identification of the longest between-class break.

Overlapping time intervals are merged before calculating
occupied class time to prevent double counting.

Break calculations include gaps between scheduled classes,
rather than time before the first or after the last class.

### 2. Workload Heatmap

The Workload Heatmap visualizes the distribution of academic
workload across weekdays and hourly time intervals.

Each cell represents the number of occupied minutes within
an hourly interval.

Color intensity represents workload density, allowing users
to identify busy hours and relatively quiet periods.

The heatmap helps students understand patterns that may
not be immediately visible in a traditional timetable.

### 3. Floral Course Distribution

The Course Distribution section calculates how much scheduled
time is allocated to each course throughout the week.

Course sessions are grouped by their normalized course codes.

For each course, the system displays:

- Course name and course code.
- Total scheduled course duration.
- Percentage of total scheduled course time.
- A horizontal duration bar.
- Course-specific colors and floral illustrations.

The percentage is calculated as:

Course Percentage = (Course Duration / Total Scheduled Duration) * 100

Unlike occupied-time statistics, course distribution uses
the sum of individual scheduled session durations.

To preserve the visual identity of the existing garden
interface, the charts reuse the same flower species and
color information assigned to each course.

Instead of using plain colored bars, repeated floral
illustrations fill the duration bars, creating a consistent
garden-inspired data visualization.

Next and Previous controls allow users to navigate through
the course list when multiple pages are required.

### 4. Free Time Finder

The Free Time Finder identifies available time intervals
within the user's existing weekly schedule.

Users can select:

- A weekday.
- A minimum free-time duration of 30, 60, 90 or 120 minutes.

The system searches for uninterrupted free intervals
between 08:00 and 18:00 that satisfy the selected duration.

The calculation merges occupied intervals and identifies
the remaining gaps within the selected time range.

Matching intervals are displayed with their start time,
end time and total available duration.

Pagination is provided when multiple results are available.

This feature helps students identify opportunities for
independent study, project work, lunch breaks or personal
activities without changing their scheduled classes.

### Technical Implementation

The analytical calculations are implemented in
`core/weekly_analytics.py`, independently from the
graphical user interface.

The interactive dashboard is implemented in
`ui/analytics_panel.py` and integrated into the existing
weekly timetable through `ui/week_view.py`.

The main analytical operations include:

- Time interval merging.
- Daily and weekly workload calculations.
- Between-class break calculations.
- Free-day detection.
- Busiest-day identification.
- Course grouping and percentage calculations.
- Hourly occupancy analysis.
- Available time interval detection.

The dashboard reads the existing course records and
recalculates its results when reopened after schedule changes.

### Design Decisions

The analytics interface was designed to preserve the
existing garden theme, including its color palette,
typography and botanical visual elements.

Separating analytical calculations from graphical rendering
improves maintainability, testability and code organization.

The dashboard provides descriptive analysis of the existing
schedule rather than automatically changing course times
or generating unrealistic scheduling recommendations.

### Testing

Nine unit tests were implemented in
`tests/test_weekly_analytics.py` to verify the analytical
calculations, including interval merging, workload analysis,
course distribution, hourly occupancy and free-time detection.

The tests also cover empty schedules and recalculation
after changes to course placement.

Manual testing was performed to verify all four dashboard
sections, tab navigation, pagination, floral visualizations
and free-time filtering.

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

### Interactive Scheduling and Analytics Modules

The interactive scheduling and analytics features extend
the existing 3D garden architecture without replacing its
original visualization or storage components.

| File | Responsibility |
| --- | --- |
| `garden-timetable-3d/core/drag_drop.py` | Time snapping, proposed course movement and conflict validation. |
| `garden-timetable-3d/core/weekly_analytics.py` | Workload calculations, interval merging, course distribution, hourly occupancy and free-time detection. |
| `garden-timetable-3d/ui/analytics_panel.py` | Interactive dashboard, summary cards, charts, floral visualizations and navigation controls. |
| `garden-timetable-3d/ui/week_view.py` | Integration of drag-and-drop scheduling and the analytics dashboard into the existing weekly garden interface. |
| `garden-timetable-3d/main.py` | Integration of mouse and keyboard events, dashboard interaction and garden updates. |
| `garden-timetable-3d/tests/test_drag_drop.py` | Unit tests for course movement and scheduling validation. |
| `garden-timetable-3d/tests/test_weekly_analytics.py` | Unit tests for statistical calculations and free-time analysis. |

### Module Organization

The following structure highlights the modules added or
extended for interactive scheduling and weekly analytics.
It is a partial view of the existing project structure.

```text
garden-timetable-3d/
├── core/
│   ├── drag_drop.py
│   └── weekly_analytics.py
├── ui/
│   ├── analytics_panel.py
│   └── week_view.py
├── tests/
│   ├── test_drag_drop.py
│   └── test_weekly_analytics.py
└── main.py
```
## Testing and Validation

The project uses automated unit tests and manual interface
testing to verify scheduling accuracy, data integrity and
application behavior.

### Automated Testing

| Test Module | Coverage |
| --- | --- |
| `tests/test_planner.py` | Course validation, conflict detection, course management, filtering, free-time calculation and JSON persistence. |
| `tests/test_bloom.py` | Garden layout, flower colors and integration with the classic planner. |
| `garden-timetable-3d/tests/` | 3D timetable behavior, garden layout, storage and local picnic functionality. |
| `garden-timetable-3d/tests/test_drag_drop.py` | Six tests covering time snapping, course movement and scheduling validation. |
| `garden-timetable-3d/tests/test_weekly_analytics.py` | Nine tests covering workload calculations, interval merging, course distribution, hourly occupancy and free-time analysis. |

### Test Results

The combined test suite was executed on 24 December 2026
after integrating the interactive scheduling and weekly
analytics features.

| Metric | Result |
| --- | --- |
| Passed tests | 78 |
| Passed subtests | 17 |
| Failed tests | 0 |
| Execution time | 6.53 seconds |

These results represent the tested development version
on 24 December 2026.

### Manual Interface Testing

| Test Scenario | Expected Behavior | Result |
| --- | --- | --- |
| Valid course movement | The course is moved to the selected day and time. | Passed |
| Conflicting course movement | Red feedback is displayed and the original placement is preserved. | Passed |
| Drag cancellation | The original schedule remains unchanged. | Passed |
| Schedule persistence | Successful changes remain available after reopening the application. | Passed |
| Garden synchronization | The garden reflects the updated course placement. | Passed |
| Weekly overview | Summary statistics reflect the existing schedule. | Passed |
| Workload heatmap | Hourly workload is visualized correctly. | Passed |
| Course distribution | Course durations, percentages and floral bars are displayed. | Passed |
| Pagination | Previous and Next controls navigate between result pages. | Passed |
| Free Time Finder | Available intervals satisfy the selected minimum duration. | Passed |

### Reproducing the Tests

From the repository root, the combined test suite can be
executed using the Python environment configured for the
3D garden application.

Windows PowerShell:

    .\garden-timetable-3d\.venv\Scripts\python.exe -m pytest -q

Automated tests and manual verification complement each
other. Unit tests validate the underlying scheduling and
analytical logic, while manual tests verify graphical
interactions and visual behavior.

All demonstrations and tests use fictional course data.

## Known Limitations

The project focuses on personal weekly course planning
and academic workload visualization. Its current scope
includes the following limitations:

- **Local operation:** The applications run locally and
  do not provide cloud synchronization or online accounts.

- **University integration:** The planner is not connected
  to official university registration systems. Course
  information must be entered by the user.

- **Scheduling constraints:** Drag-and-drop scheduling
  checks course overlaps but does not determine instructor
  availability, classroom availability or official
  university scheduling restrictions.

- **Storage compatibility:** The classic planner and Bloom
  share the same timetable, while the standalone 3D garden
  application uses a separate data model and storage format.

- **Free-time analysis:** The Free Time Finder in the 3D
  application analyzes available intervals within the
  predefined 08:00–18:00 time window.

- **Descriptive analytics:** The analytics dashboard
  evaluates the existing schedule but does not automatically
  optimize or generate an alternative timetable.

- **Hardware requirements:** The 3D garden requires a
  desktop environment with compatible OpenGL support.

- **Local picnic demonstration:** The picnic feature
  demonstrates shared availability using fictional local
  profiles rather than real network communication.

These limitations define the current implementation
scope and distinguish the application from a complete
university scheduling or registration system.

## Technologies and Libraries

The main application logic, scheduling algorithms,
analytical calculations and graphical interfaces are
implemented in Python.

| Technology or Library | Purpose |
| --- | --- |
| Python | Core programming language. |
| Tkinter and ttk | Classic desktop interface and 2D Bloom visualization. |
| Ursina | Interactive 3D environment and graphical interface. |
| Panda3D | Underlying 3D rendering engine. |
| datetime | Time parsing, validation and scheduling operations. |
| dataclasses | Structured course records and immutable course updates. |
| json | Reading and writing timetable data. |
| pathlib, os and tempfile | File management and safe persistence operations. |
| sqlite3 | Local storage for the picnic demonstration. |
| unittest | Automated testing of the classic application. |
| pytest | Automated testing of scheduling, analytics and 3D components. |
| Git and GitHub | Version control, collaboration and contribution tracking. |
| Visual Studio Code | Development and debugging environment. |

The external Python dependencies required by the 3D
application are listed in
[garden-timetable-3d/requirements.txt](garden-timetable-3d/requirements.txt).

## Data Sources and Privacy

The application does not require an external dataset.
Example timetables and demonstration profiles use
fictional data created for development and testing.

Course information can be entered manually or loaded
from compatible local timetable files.

The application does not require real personal records,
passwords or health information. Test data and public
demonstrations use fictional examples.

## External Code and AI Tool Usage

ChatGPT and Codex were used as development assistance tools
during the project.

AI assistance included:

- Exploring design and implementation alternatives.
- Generating and refining code suggestions.
- Developing scheduling and analytics features.
- Identifying and resolving programming errors.
- Preparing unit tests and validation scenarios.
- Improving code explanations and project documentation.

The team members directed the project requirements,
integrated and tested the implementations, and managed
their individual contributions through GitHub.

Python libraries provide the required graphical,
storage and testing functionality. Scheduling operations
and analytical calculations are implemented within the
project's Python source code.

The application does not depend on an external AI service
during runtime.

## Contributions

| Contributor | Scope | Implementation and records |
| --- | --- | --- |
| **Sevgi Çontu** | Stages 1–3 · Course model, scheduling and first desktop interface | Set up the repository and initial documentation. Implemented course creation and listing, field validation, overlap detection, weekly grouping and sorting, and the console examples. Built the first Tkinter form, feedback dialogs and five-column table. See `3cfd260`, `0e0063e`, `82e4d03`, `a10f933` and `967bbf4`. |
| **Sıla Ezgi Çelebi** | Stages 4–6 · Extended management, analysis and interface improvements | Connected automatic table refresh, added confirmed deletion and conflict-aware editing, and implemented day filtering, name/code search and free-time analysis. Added the file dialogs. See `d675367`, `8570b82`, `ca2553b` and `c71b6f0`. Implemented JSON storage and validation before replacement in `0ca1a8d`. Integrated Bloom into the classic planner. |

### Additional Contributions — Sevgi Çontu

On 24 December 2026, Sevgi Çontu extended the existing
weekly garden timetable with interactive scheduling
and analytical features.

| Component | Individual Contribution |
| --- | --- |
| Drag-and-Drop Scheduling | Course movement, 15-minute time snapping, duration preservation, conflict validation and visual feedback. |
| Weekly Overview | Weekly statistics, daily workload charts, busiest-day detection and break analysis. |
| Workload Heatmap | Hourly occupancy calculations and workload visualization. |
| Floral Course Distribution | Course grouping, duration and percentage calculations, botanical bar charts and pagination. |
| Free Time Finder | Available interval detection, minimum duration filtering and result pagination. |
| Application Integration | Integration of scheduling and analytics features into the existing weekly garden interface. |
| Software Testing | Six drag-and-drop and nine weekly analytics unit tests, together with manual interface testing. |

These extensions preserve the original garden concept
and visual identity developed by Sıla Ezgi Çelebi.

The changes were developed and committed on the
`sevgi-development` branch on 24 December 2026.

The weekly analytics implementation is recorded in
commit `e48ccd3`.

**Shared work.** The initial implementation entered `main` through pull request #1 (`e686662`). The extensions build on the same course model and planner. The team still needs to review integration, run the joint acceptance checks and agree on the release scope.

### Garden Timetable design and implementation

Sıla Ezgi Çelebi developed the Garden Timetable concept and directed its product design, visual identity and interaction design. A course appears as a group of flowers, and the distance between groups communicates the length of a break. Bloom uses this idea for a daily walk. The 3D application extends it to an entire week.

| Application | Demonstrated behavior | Integration status |
| --- | --- | --- |
| Bloom · Tkinter | The garden and classic table share a planner. A course added in the garden appears in the table on return. | Integrated into `gui.py`. Both views use the same `TimetablePlanner` instance. |
| Garden Timetable · Ursina and Panda3D | A continuous seven-day path maps class duration to flower-bed length and breaks to walking distance. Selecting flowers opens course details. A weekly view links back to day entrances. | Standalone application in [garden-timetable-3d/](garden-timetable-3d/). Its JSON format differs from the classic planner's format. |

The 3D prototype also demonstrates shared availability using a fictional local profile. Sending an invitation records one person's consent. The other role must accept before a picnic appears. SQLite stores the invitation locally. There are no network accounts or cross-device invitations.

The 3D application uses its own course records. Keep its saves separate from classic and Bloom exports.








