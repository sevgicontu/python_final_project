"""A compact in-garden lesson card."""

from textwrap import wrap

from ursina import Entity, camera, color
from core.time_mapping import format_time
from ui.hud import MUTED, PANEL, button, rect, text


class CourseDetails:
    def __init__(self, close):
        self.root = Entity(parent=camera.ui, enabled=False, z=-.1)
        rect(self.root, 0, 0, .406, .404, PANEL).collider = "box"
        self.accent = rect(self.root, 0, .200, .406, .0025)
        self.code = text(self.root, x=-.177, y=.159, size=.81, tint=MUTED)
        button(self.root, '×', .166, .160, .046, close, height=.042, size=1.12)
        self.title = text(self.root, x=-.177, y=.099, size=1.37, serif=True)
        self.hours = text(self.root, x=-.177, y=.047, size=.90,clock=True)
        rect(self.root, 0, .019, .354, .001)
        text(self.root, 'ROOM', x=-.177, y=-.013, size=.68, tint=MUTED)
        text(self.root, 'INSTRUCTOR', x=-.002, y=-.013, size=.68, tint=MUTED)
        self.room = text(self.root, x=-.177, y=-.040, size=.85)
        self.instructor = text(self.root, x=-.002, y=-.040, size=.85)
        text(self.root, 'NOTES', x=-.177, y=-.080, size=.68, tint=MUTED)
        self.notes = text(self.root, x=-.177, y=-.102, size=.79)
        self.notes.origin = (-.5, .5)

    def show(self, course):
        self.code.text = course.code
        self.title.text = '\n'.join(wrap(course.name, 20))
        self.title.scale = 1.03 if len(course.name)>18 else 1.28
        self.title.scale = min(self.title.scale_x, .35/max(.01,self.title.width), 2.21/max(1,len(self.title.lines)))
        self.hours.text = f'{format_time(course.start)} – {format_time(course.end)}'
        self.room.text = course.room or '—'
        self.instructor.text = course.instructor or '—'
        self.notes.text = '\n'.join(wrap(course.notes or '—', 31))
        for label,bound,normal in [(self.notes,.35,.79),(self.room,.165,.85),
                                   (self.instructor,.167,.85),(self.code,.29,.81)]:
            label.scale = min(normal,bound/max(.01,label.width))
        self.accent.color = color.rgb32(*course.color)
        self.root.enabled = True
        self.adjust()

    def adjust(self):
        self.root.position = (camera.aspect_ratio / 2 - .245, .068, -.10)

    def close(self):
        self.root.enabled = False
