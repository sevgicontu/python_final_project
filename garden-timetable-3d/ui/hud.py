"""The always-visible day title, day navigation, and spatial schedule."""

from pathlib import Path
from functools import lru_cache
from panda3d.core import DynamicTextFont, Filename, FontPool
from ursina import Button, Entity, Text, camera, color
from core.time_mapping import format_time

DAYS = ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')
INK = color.rgb32(233, 232, 215)
MUTED = color.rgb32(165, 186, 175)
RULE = color.rgba32(175, 208, 183, 93)
PANEL = color.rgba32(9, 22, 22, 249)
ACTION = color.rgb32(41, 79, 66)
FIELD = color.rgb32(26, 47, 43)
FONTS = Path(__file__).resolve().parents[1] / 'assets' / 'fonts'


def configure_fonts():
    from ursina import application
    application.fonts_folder = FONTS
    if (FONTS/'lato.ttf').exists():
        Text.default_font = 'lato.ttf'
    if (FONTS/'ibmplexmono.ttf').exists():
        Text.default_monospace_font = 'ibmplexmono.ttf'


@lru_cache(maxsize=3)
def face(name):
    path = FONTS / (name+'.ttf')
    if path.exists():
        font = DynamicTextFont(Filename.from_os_specific(str(path)))
        if font.isValid():
            font.setPixelsPerUnit(96)
            font.setLineHeight(1.)
            return font


def text(parent, value='', x=0, y=0, size=1, tint=INK, align=-.5, serif=False, italic=False, clock=False):
    label = Text(parent=parent, x=x, y=y, scale=size, color=tint,
                 origin=(align, 0), z=-.03, use_tags=False)
    font = face('ibmplexmono' if clock else 'lora' if serif or italic else 'lato')
    if font:
        label._font = font
    label.text = value
    return label


def rect(parent, x, y, width, height, tint=RULE):
    return Entity(parent=parent, model='quad', x=x, y=y, scale=(width, height), color=tint)


def button(parent, label, x, y, width, action, height=.047, size=.83, tint=None):
    item = Button(parent=parent, text=label, x=x, y=y, z=-.04, scale=(width, height), shader=None,
                  color=tint or color.rgba32(10, 23, 23, 206),
                  highlight_color=color.rgb32(50, 91, 75),
                  pressed_color=color.rgb32(48, 70, 56), text_color=INK)
    if label:
        item.text_size = size
        item.highlight_text_size = size
    item.on_click = action
    return item


class Hud:
    def __init__(self, app):
        self.app = app
        self.root = Entity(parent=camera.ui)
        self.header = Entity(parent=self.root, y=.398)
        text(self.header, 'G A R D E N   T I M E T A B L E', y=.056, size=.69, align=0, tint=MUTED)
        self.day = text(self.header, x=0, y=-.003, size=3.42, serif=True, align=0)
        button(self.header, '‹', -.285, 0, .052, lambda: app.change_day(-1),size=1.39)
        button(self.header, '›', .285, 0, .052, lambda: app.change_day(1),size=1.39)
        self.caption = text(self.header, x=0, y=-.058, size=.71, align=0, tint=MUTED)
        rect(self.header, -.105, -.060, .035, .0011)
        rect(self.header, .105, -.060, .035, .0011)
        self.week = button(self.root, 'Weekly timetable', 0, .424, .204,
                           app.show_week, tint=ACTION)
        self.meet = button(self.root, 'Picnic', 0, .361, .204, app.open_social)
        self.footer = Entity(parent=self.root, y=-.437)
        rect(self.footer,0,-.004,4,.093,color.rgba32(5,15,19,158)).z = .01
        self.edge = Entity(parent=self.footer)
        text(self.edge, 'W / S   Walk     Scroll   Step', y=.012, size=.76)
        text(self.edge, 'Right drag   Look     Click   Inspect', y=-.016, size=.67, tint=MUTED)
        self.settings = button(self.footer, 'Settings', 0, -.008, .105, app.open_settings)
        self.courses = button(self.footer, 'Courses', 0, -.008, .105, app.open_editor)
        self.strip = Entity(parent=self.footer, y=.005)
        self.track = rect(self.strip, 0, 0, .55, .0025)
        self.marker = rect(self.strip, -.275, 0, .003, .027, INK)
        self.marker.z = -.019
        self.blocks = []
        self.course_labels = []
        self.adjust()

    def adjust(self):
        margin = camera.aspect_ratio / 2 - .045
        self.edge.x = -margin
        self.week.x = margin - .102
        self.week.y = .424 if camera.aspect_ratio > 1.13 else .271
        self.meet.x = self.week.x
        self.meet.y = self.week.y - .058
        self.settings.x = margin - .0525
        self.courses.x = margin - .1715
        self.strip.enabled = camera.aspect_ratio > 1.12
        self.edge.enabled = camera.aspect_ratio > 1.42

    def show_day(self, weekday, beds, length, start=0):
        from ursina import destroy
        for item in self.blocks + self.course_labels:
            destroy(item)
        self.blocks.clear()
        self.course_labels.clear()
        self.day.text = DAYS[weekday]
        big = self.app.store.settings.readable
        self.day.scale = 3.6 if big else 3.14
        self.caption.scale = .86 if big else .71
        self.edge.scale = 1.13 if big else 1
        self.caption.text = ('N O   C L A S S E S' if not beds
                             else f'{len(beds)}   ' + ('C L A S S' if len(beds) == 1 else 'C L A S S E S'))
        for bed in beds:
            center = (bed.start + bed.end - 2*start) / 2 / length * .55 - .275
            block = rect(self.strip, center, .005 * bed.side, bed.length / length * .55, .008,
                         color.rgb32(*bed.course.color))
            block.z = -.008
            self.blocks.append(block)
        if beds:
            first = beds[0]
            last = max(beds, key=lambda bed: bed.end)
            self.course_labels.append(text(self.strip, format_time(first.course.start),
                                           (first.start-start) / length * .55 - .275, -.030, .73, INK,clock=True))
            self.course_labels.append(text(self.strip, format_time(last.course.end),
                                           (last.end-start) / length * .55 - .275, -.030, .73, INK, align=.5,clock=True))

    def update(self, fraction):
        self.marker.x = max(-.275, min(.275, -.275 + .55 * fraction))
        self.adjust()
