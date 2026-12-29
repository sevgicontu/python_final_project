# Garden Timetable 3D · Bloom

*An entire week, reimagined as a walk through a night garden.*

Explore all seven days along a continuous stone path. Each course becomes a cluster of flowers: longer classes occupy longer flower beds, while longer breaks create more space between them. The application provides an English-language interface and a conventional weekly timetable alongside its spatial view.

![The night garden](docs/previews/monday.png)

[Return to the main project documentation](../README.md)

## Getting started

### Windows launcher

If you are using the separately distributed Windows package, run **Baslat.py** inside the **Windows** folder. That distribution loads its Python 3.13 (64-bit) dependencies from the adjacent `lib` directory. Keep these files together. You can also start it from PowerShell:

```powershell
python .\Baslat.py
```

### Installation from source

Extract the source archive to a writable directory, or open `garden-timetable-3d/` in your repository checkout. Run the following commands from the directory containing this application's `main.py`.

Python 3.13, a graphical desktop session and an OpenGL-capable graphics driver are required. An internet connection is needed to install the packages initially; the application itself runs locally.

**Windows PowerShell**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

**macOS Terminal**

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

The commands below assume the virtual environment is active. On Windows, use `.\.venv\Scripts\python.exe` instead of `python` if you have not activated it.

| Command | Behavior |
| --- | --- |
| `python main.py` | Start at the entrance corresponding to the computer's current weekday. |
| `python main.py --monday` | Open Monday using the same saved schedule. |
| `python main.py --week` | Open the horizontal weekly timetable directly. |
| `python main.py --quality Low` | Reduce rendering density at startup. |
| `python main.py --store data/demo.json` | Use an alternate schedule file. If it does not exist, initialize it with ten example courses. |

## Navigation and course management

| Control | Action |
| --- | --- |
| W / S or Up / Down | Walk forward or backward. |
| Mouse wheel | Move along the path in either direction. |
| Right-mouse drag | Change the viewing angle. |
| Left-click a flower | Highlight its cluster and open course details. |
| Left / Right arrows or day buttons | Jump to the previous or next day's entrance. |
| Weekly timetable | View the complete week. |
| Esc | Close the active panel or return from the timetable to the garden. |

![Weekly timetable](docs/previews/weekly-compact.png)

In **Weekly garden**, time progresses from left to right. The current day is highlighted in purple and marked TODAY. Selecting a day opens its garden entrance; **Garden** returns to the previous position. Course blocks align with their start and end minutes. Overlapping courses occupy separate sub-lanes. Short blocks may show only a course code or color strip; selecting a block or an entry in **Agenda** reveals the full details.

In **Courses**, select a weekday and choose **New course**, or select an existing entry to edit it. Use `HH:MM` for times and `#RRGGBB` for colors. `24:00` is valid only as an end time. **Save course** warns about an overlap; a second confirmation through **Save anyway** preserves both courses. **Delete** followed by **Confirm** removes a course. Courses sharing a code use the same color and flower species.

## Spatial model: translating time into distance

`core/time_mapping.py` defines the original daily mapping, while `core/week_path.py` calculates the entrance positions for the seven-day path. Both modules are independent of the graphics libraries.

```text
position = day_entry + 3.8 + (minute - first_course_start) × 0.055
```

A 90-minute class spans 4.95 scene units; a 30-minute break spans 1.65. A NumPy arc-length lookup table preserves distance along the curved path's centerline. Concurrent courses are assigned to the opposite side first, then to additional lanes when needed. The 6.5 units after the final flower bed accommodate the picnic clearing and transition. An empty day retains a 15-unit wildflower section and the same exit distance.

During movement, a binary search over sorted day entrances maps camera distance to the current weekday. Illuminated arches and day signs mark the transitions without rebuilding the world. Walking stops at the end of Sunday; the day-navigation buttons can wrap between Sunday and Monday.

## Friends and Picnic

**Picnic → Friends** introduces username-based friendships and picnic invitations. It is a local prototype running on one computer, not a networked account system. The initial fictional profiles `You` and `Mira` are already friends.

1. In **Friends**, enter a username and select **Create profile**. Usernames must contain 3–20 ASCII letters, digits or underscores. They are unique regardless of capitalization.
2. Create a second profile. Use **Switch profile** to return to the first profile, enter the second username and select **Add friend**.
3. Switch to the recipient profile and choose **Accept** or **Decline**. A pending outgoing request can be withdrawn with **Cancel**.
4. Select **Picnic invite** next to an accepted friend, then choose a day and a 30-minute example time slot. The sender's consent is recorded immediately; the picnic is not set up until the recipient accepts.
5. Switch to the recipient and choose **Accept**. **Visit the picnic** takes you to the blanket and basket in the garden. **Cancel picnic** removes the meeting. A new course that conflicts with the meeting invalidates the invitation.

![Picnic clearing from the earlier visual milestone](docs/previews/picnic.png)

*The existing picnic scene, captured before the Friends extension.*

Profiles, friendship requests, the active username and the current invitation are persisted in separate JSON files through Python's standard `json` module. Invitations can be sent only to accepted friends. All local profiles use the same example availability, with times overlapping the current timetable excluded. One picnic invitation is stored at a time.

Profile switching is a demonstration control, not secure authentication. There is no cross-device messaging or synchronization of separate personal schedules. Previous SQLite records remain untouched and are not migrated automatically; the new JSON files start with the example profiles.

### Future networked design

An authenticated Python service could allow each user to choose which availability intervals to share. It would return only the permitted intersection of those intervals. An invitation record would contain two account identifiers, precise UTC start and end times, a version number and the timestamps of both confirmations. The sender's consent would be recorded at creation; the recipient's consent would be collected only from the recipient's authenticated session.

The server would validate the current availability and invitation version within the same database transaction. Clients would refresh once both confirmations were recorded. Revoking permission or introducing a time conflict would invalidate the meeting. This service is a proposed extension and is not included in the present release.

## Personalization

![Personalization controls](docs/previews/settings.png)

In **Settings**, select a value button to cycle through its options. Choose **Save settings** to apply your preferences or **Cancel** to close without saving.

- **Graphics quality** adjusts vegetation and particle density. **Night palette** changes the forest and fog; Moonlight, Twilight and Jade preserve saved course colors.
- **Flower brightness** changes the intensity of flower heads. **Night sounds** offers three volume levels and an off setting. Wind and nocturnal ambience are generated as a Python-produced audio loop.
- **Garden companion** offers a butterfly, cat, rabbit or None. The butterfly moves near the camera; the cat and rabbit rest near the entrance of each section.
- **Reduced motion** stops flower and companion animation and reduces the number, speed and movement range of fireflies. **Larger text** increases the size of headings, navigation hints, timetable labels and course details.

## Data and architecture

The standalone 3D application has its own timetable format, independent of the classic planner and integrated 2D Bloom. A missing schedule is initialized with sample courses; an existing schedule is loaded instead. Use fictional schedules for public demonstrations and do not commit personal timetable exports or generated profile records.

| Data | Storage strategy |
| --- | --- |
| Courses and settings | A compact, portable, versioned JSON document. A temporary file is written completely before replacing the destination. |
| Social profiles and active username | `users.json` |
| Friendship relationships and requests | `friends.json` |
| Current picnic invitation | `invitations.json` |

The three social files are stored in a `timetable.json.social/` directory beside the selected timetable. Each is replaced atomically after a complete write. The storage design assumes one application session at a time.

When opening a version 1 timetable, new preferences receive their default values. Before the first course or settings write, the original file is preserved once as `timetable.json.v1.bak`; the new record uses version 2. To restore the older version, close the application, retain a copy of the current file, and copy the backup to `timetable.json`. Keep the timetable and its social directory together when moving local data.

| Module | Responsibility |
| --- | --- |
| `main.py` | Coordinates the single Ursina render loop, garden state, views and input handling. |
| `core/` | Graphics-independent calculations, scheduling, storage and social logic. |
| `core/social_profiles.py` | Username validation, profile switching, friendship requests and acceptance. |
| `core/picnic.py` | Available slots, invitation lifecycle, persistence and conflict reconciliation. |
| `garden/flowers.py` | Procedural petals, bells, pollen and species-specific flower geometry. |
| `garden/lights.py` | Firefly rendering through two dynamic point arrays. |
| `garden/friends.py` | Three-dimensional companion meshes and accessories. |
| `ui/` | Timetable, course editor, details, settings and social panels. |

Panda3D renders batched triangle and point geometry in a single scene. Character portraits reuse the same models beneath the interface camera. Typography uses Lora for headings, Lato for body text and controls, and IBM Plex Mono for time labels. The font files and SIL Open Font License notices from Google Fonts are stored in `assets/fonts/`; Ursina's built-in fonts provide a fallback.

## Verification and limitations

From the 3D application directory, with the virtual environment active:

```sh
python -m pytest -q
python main.py --preview-dir preview_check
python main.py --snapshot-dir snapshot_check
```

The first graphical command exercises selection, Esc, navigation, day transitions, invitations, course editing, persistence and three window sizes using temporary example data. The second captures startup and the weekly view using a temporary copy of the selected schedule. Both require a real graphical window and close when the check completes. Screenshots can contain personal course details.

The earlier 3D version was verified on 64-bit Windows with Python 3.13; macOS has not been verified. The latest Friends interface still requires graphical acceptance testing on the target computer. For the updated social workflow, verify profile creation, duplicate-name rejection, request acceptance and cancellation, picnic confirmation and persistence after restarting.

A landscape window is recommended. Some controls may become crowded below 740 × 640 pixels. Scene construction can briefly make the window unresponsive at startup, after course changes or when switching graphics quality. Choose Low for dense schedules. Rear flower beds may be harder to select when many courses overlap; **Agenda** lists every course separately. Do not edit the same local data from two running instances simultaneously.
