<div align="center">

# bloom.
### A Garden of Time

**Course Timetable Planner · Programming with Python**

*Every course is a flower. Every path is a day. Every gap is time made visible.*

[Overview](#overview) · [Design evolution](#design-evolution) · [Features](#features) · [Installation](#installation) · [Architecture](#architecture) · [Contributions](#contributions)

<img src="garden-timetable-3d/docs/previews/monday.png" alt="Bloom's interactive three-dimensional night garden, with illuminated course flowers along a winding path" width="100%">

*Garden Timetable 3D — a running prototype of the spatial timetable concept.*

</div>

## Overview

Bloom began with a straightforward question: **what if a weekly timetable were not just something we read, but a space we could explore?**

This project combines a conventional Python course planner with an alternative, garden-inspired interface. The classic planner supports structured scheduling and everyday course management. Bloom reinterprets the same kind of information through a visual language of flowers, paths, distance and movement. Its standalone 3D extension turns the week into a continuous landscape and introduces a local social planning demonstration.

| Experience | Purpose | Entry point |
| --- | --- | --- |
| Classic planner | Manage, filter and validate a weekly timetable. | `python gui.py` |
| Bloom · 2D | Explore the selected day through an interactive garden sharing the classic planner's data. | **Garden View** in the classic planner |
| Garden Timetable · 3D | Walk through seven days, inspect flowers, switch to a weekly calendar, personalize the garden and try local social planning. | `garden-timetable-3d/main.py` |

The classic planner and the 2D garden share a single schedule. The 3D application is a separate prototype with its own data model and storage format.

## Design evolution

The garden concept, visual direction and interaction design were developed by **Sıla Ezgi Çelebi**. The following progression documents the decisions that transformed a conventional course-management assignment into a spatial planning experience. Concept studies are explicitly distinguished from screenshots of working software.

### 01 · The functional foundation

The first interface concentrated on a clear timetable: course names, codes, weekdays, start and end times. Scheduling rules, input validation and conflict detection established the foundation on which the visual experience could be built.

<img src="docs/classic.png" alt="Classic timetable planner with a structured table and course-management controls" width="85%">

*Working classic planner — the functional starting point.*

### 02 · Exploring a different way to represent time

The design moved beyond conventional rows and columns. Early visual studies explored a dark botanical environment, pointillist flowers, a curved stone path and distinct color groups for courses. The purpose was to establish a coherent metaphor, not merely to decorate a timetable.

| Concept exploration A | Concept exploration B |
| --- | --- |
| ![Pointillist garden concept with course islands and a winding path](docs/design-evolution/concept-study-01.jpg) | ![Alternative botanical dashboard concept with a path and daily information panel](docs/design-evolution/concept-study-02.jpg) |

*Visual concept references, December 22, 2026 — proposed art direction, not application screenshots.*

The explorations helped define a set of design decisions: a course should become a recognizable flower; the order of classes should determine the path; breaks should create visible space; and course details should be accessible without overwhelming the landscape. The initial aesthetic was deliberately separated from the implementation so the interface could be evaluated as a functioning product.

### 03 · From visual concept to an interactive 2D prototype

The next milestone was a working Tkinter garden. Instead of relying on a static background, the interface calculated flower positions and drew a navigable scene from course data. Users could select a day, move along the path and inspect a course.

<img src="docs/design-evolution/first-tkinter-prototype.png" alt="Early working Bloom prototype with a curved path, flower clusters, day controls and an Algorithms course detail card" width="100%">

*Early working prototype — screenshot preserved in the Bloom design presentation dated December 22, 2026.*

Integration with the classic planner then made the garden part of the scheduling workflow. A course planted in Bloom appears in the classic table, and the same validation rules apply in both views.

<img src="docs/bloom.png" alt="Integrated Bloom garden displaying an interactive course and its time" width="100%">

*Integrated 2D Bloom view — the garden becomes an alternative interface for the same planner.*

### 04 · Extending the metaphor into three dimensions

The standalone Ursina/Panda3D prototype introduces a first-person walk through an interconnected seven-day garden. Each course is represented by a flower bed, and both lesson duration and the length of a break influence the geometry. The visual language of the early studies becomes an interactive spatial model rather than a fixed illustration.

| Spatial experience | Structured overview |
| --- | --- |
| ![Three-dimensional night garden](garden-timetable-3d/docs/previews/monday.png) | ![Weekly timetable with seven days and course blocks](garden-timetable-3d/docs/previews/weekly-compact.png) |

*Working 3D screens — walking through time and reading the week at a glance.*

### 05 · Personalization and social planning

The garden grows beyond individual scheduling. Night palettes, companion animals, flower brightness, sound and accessibility settings let users shape the atmosphere. The picnic concept gives shared free time a spatial destination in the garden.

| Personalize the experience | Meet in the garden |
| --- | --- |
| ![Garden personalization settings](garden-timetable-3d/docs/previews/settings.png) | ![Confirmed picnic with a blanket, basket and companion](garden-timetable-3d/docs/previews/picnic.png) |

*Existing 3D screenshots from the picnic and settings milestone.*

The Friends extension develops the original two-role picnic demonstration into a local username-based workflow. Users can create profiles, send and respond to friend requests, and invite accepted friends to a selected free-time slot. The social data is stored in JSON. The screenshots above document the preceding visual milestone; they do not depict the newly added Friends panel.

### Design language: before and after

| Original approach | Bloom interpretation | Functional meaning |
| --- | --- | --- |
| Timetable row | Flower or flower bed | A scheduled course |
| Chronological list | Continuous path | The order of the day |
| Course duration | Length of a flower bed in 3D | Time spent in class |
| Empty timetable interval | Distance between flower beds | A break between classes |
| Course code | Consistent color and flower identity | Recognizable recurring course |
| Selected row | Interactive flower detail card | Course information on demand |
| Shared free time | Picnic clearing | A meeting opportunity |

Bloom retains the weekly table because a spatial interface and a conventional timetable solve different problems. The table supports quick comparison; the garden offers an alternative way to navigate and interpret a day.

## Features

| Classic planner and 2D Bloom | Standalone 3D garden |
| --- | --- |
| Add, edit and delete courses | Walk through a continuous seven-day landscape |
| Validate times and reject overlapping classes | Inspect individual course flowers |
| Sort and group the weekly schedule | Open a weekly timetable or agenda |
| Filter by weekday, name or code | Add, edit and delete courses; warn about overlaps |
| Detect available time intervals | Customize palettes, companions, sound and graphics |
| Save and load validated JSON timetables | Create local profiles and manage friend requests |
| Switch between table and garden views | Send, accept or cancel a picnic invitation |

### Friends and Picnic · local prototype

1. Open **Picnic → Friends**.
2. Enter a username and choose **Create profile**. Create a second profile to demonstrate the interaction.
3. Use **Switch profile** to return to the first profile. Enter the second username and select **Add friend**.
4. Switch to the recipient and accept or decline the request.
5. Select **Picnic invite** next to an accepted friend and choose an available 30-minute slot.
6. Switch to the recipient and accept the invitation. The picnic becomes available only after confirmation.

Usernames are 3–20 ASCII letters, numbers or underscores, with case-insensitive uniqueness. Self-requests and duplicate requests are rejected. Existing course times are checked against the demonstration availability; a new conflict invalidates the invitation.

**Scope:** all profiles operate locally on one device. Profile switching is a demonstration mechanism, not secure sign-in. The application uses example availability rather than separate synchronized personal schedules, and stores one active picnic invitation at a time. Cross-device messaging and live account synchronization are outside this release.

## Installation

### Classic planner and 2D Bloom

The classic application uses Python's standard library and Tkinter. A desktop Python installation with Tk support is required.

```bash
git clone https://github.com/sevgicontu/python_final_project.git
cd python_final_project
python -m tkinter
python gui.py
```

For the command-line demonstration, run `python main.py`. On systems where Python is invoked as `python3`, use that command instead.

To try Bloom with fictional data, open [examples/bloom.json](examples/bloom.json) using **Load Timetable**, choose Monday, and open **Garden View**. Use the arrow keys or click the path to move; hover over flowers for course information. Return through **Classic view**. Save existing work before importing an example.

### Garden Timetable 3D

Use Python 3.13, a graphical desktop and an OpenGL-capable graphics driver. From the repository root:

**Windows PowerShell**

```powershell
cd garden-timetable-3d
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

**macOS / Linux terminal**

```bash
cd garden-timetable-3d
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Windows is the documented target platform; macOS and Linux behavior has not been verified for this update. Initial package installation requires internet access. The running application is local.

| Optional launch argument | Behavior |
| --- | --- |
| `--monday` | Open at Monday's entrance. |
| `--week` | Open the weekly timetable directly. |
| `--quality Low` | Reduce graphical density. |
| `--store data/demo.json` | Use an alternate local timetable. A missing file is initialized with example courses. |

**3D controls:** W/S or mouse wheel to walk, right-mouse drag to look around, left/right arrows to change days, left-click to inspect a flower, and Esc to dismiss the active panel.

See the [detailed 3D guide](garden-timetable-3d/README.md) for additional controls, data format and limitations.

## Using the classic planner

Enter a course name, code, weekday and start/end times in `HH:MM` format, then select **Add Course**. Adjacent classes are permitted; overlaps on the same day are rejected. Select an existing row to edit or delete it. A conflicting edit preserves the original course; deletion requires confirmation. Use the day filter or search by name/code, and **Clear Filters** to restore the full list.

**Free Time** calculates breaks within a selected daily interval (08:00–18:00 by default), including courses hidden by a search. **Save Timetable** exports the entire schedule as a UTF-8 JSON list. **Load Timetable** validates a replacement before modifying the current week. A malformed or conflicting file leaves the current schedule unchanged. Save before closing; the classic planner does not autosave.

## Architecture

The repository contains a lightweight classic planner, an integrated 2D visualization and a separate 3D application. The distinction keeps the core scheduling workflow usable independently of the graphics layer.

```mermaid
flowchart LR
    A[Course data] --> B[Validation and planner]
    B --> C[Classic timetable]
    B --> D[2D Bloom]
    B --> E[JSON persistence]
    F[3D course store] --> G[Week path and time mapping]
    G --> H[3D garden]
    F --> I[Weekly view]
    F --> J[Local social planning]
    J --> K[Profile and invitation JSON]
```

| Module | Responsibility |
| --- | --- |
| `course.py` / `planner.py` | Course validation, scheduling, sorting, conflict detection and course management. |
| `analytics.py` | Day/name/code filtering and free-time calculation. |
| `persistence.py` | Validated JSON import/export for the classic planner. |
| `gui.py` / `bloom.py` | Classic Tkinter interface and integrated Bloom view (main branch module name). |
| `garden-timetable-3d/core/` | Independent data model, storage, layout and social logic. |
| `garden-timetable-3d/garden/` | Procedural geometry, scene elements, movement, flowers, lights and sound. |
| `garden-timetable-3d/ui/` | Weekly timetable, course editor, details, settings and social panels. |
| `garden-timetable-3d/main.py` | Application entry point and render-loop coordination. |

### Translating time into space

For a course within a day, the 3D layout uses a linear time-to-distance mapping:

```text
position = day_entry + 3.8 + (minute - first_course_start) × 0.055
```

At this scale, a 90-minute class spans 4.95 scene units and a 30-minute break spans 1.65. A curved path uses an arc-length representation so that movement follows the spatial distance rather than the raw curve parameter. Overlapping classes occupy separate lanes; empty days retain their own walkable section.

The design therefore connects presentation decisions directly to the scheduling model.

### Storage

| Data | Format |
| --- | --- |
| Classic timetable | JSON list of course records, saved and loaded by the user. |
| 3D timetable and settings | Versioned JSON document. |
| Local profiles and active username | `users.json` |
| Friendship relationships and requests | `friends.json` |
| Current picnic invitation | `invitations.json` |

The three social files are created under `timetable.json.social/` beside the selected 3D timetable. The standard Python `json` module is used, and files are replaced after a complete temporary write. The classic and 3D timetable formats are separate. Existing SQLite invitation records from the earlier prototype are not automatically migrated.

Keep personal exports and generated profile data outside the public repository. Use fictional records for demonstrations and testing.

## Testing

From the repository root, run the classic planner's automated checks:

```bash
python -m unittest discover -s tests -v
```

For the 3D application, activate its virtual environment, enter `garden-timetable-3d/`, and run:

```bash
python -m pytest -q
python main.py --preview-dir kontrol
```

The graphical preview requires a working desktop and graphics driver. Verify that the classic planner's course management, filtering and persistence still work, then check the 3D garden, weekly view, profile creation, duplicate-name validation, friend request lifecycle, invitation acceptance and restoration after restarting. The latest social changes require graphical acceptance testing on the target machine before release.

## Contributions

| Contributor | Development scope |
| --- | --- |
| **Sevgi Çontu** | Repository setup, initial course model, scheduling rules, field validation, overlap detection, weekly ordering, console examples and initial Tkinter interface. |
| **Sıla Ezgi Çelebi** | Automatic table refresh, course editing and deletion, filters, free-time analysis, file dialogs, JSON persistence, Bloom's original product concept, visual identity and interaction design, integration of the 2D garden, and development of the 3D garden and local social planning extension. |
| **Shared work** | Integration, testing, peer review, final documentation and demonstration. |

The development history, commits and pull requests document individual implementation contributions. Earlier scheduling and interface records include `3cfd260`, `0e0063e`, `82e4d03`, `a10f933` and `967bbf4` (Sevgi), and `d675367`, `8570b82`, `ca2553b`, `c71b6f0` and `0ca1a8d` (Ezgi). The initial implementation entered `main` through pull request #1 (`e686662`). See the [Garden Timetable design and contribution notes](garden-timetable-3d/docs/KATKI.md) for more detail.

## Development status

The core planning workflow and garden prototypes are implemented. The current focus is integrating and reviewing the Friends extension, completing graphical acceptance tests and preparing the final submission. Secure account authentication, cross-device synchronization, date-specific notifications and automatic alternative schedules remain potential future developments, not features of this release.

---

<div align="center">

**bloom.** — *A different way to experience the time we plan.*

Programming with Python · Course Timetable Planner

</div>
