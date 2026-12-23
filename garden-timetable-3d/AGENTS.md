# Garden Timetable

The README defines the launch and verification commands. This is a Python desktop assignment with one Ursina/Panda3D render loop.

- Keep schedule validation, JSON persistence, and time mapping independent of the renderer.
- Keep distance measurements on the path centerline in metres. Store times as integer minutes since midnight.
- Build flower dots as Panda3D batch geometry. Use short group-level volumes for selection.
- Run `python -m pytest -q` and inspect a native-window capture after changing layout, rendering, or picking.
- Keep the desktop UI in Ursina. Preview writes must use a temporary timetable.
