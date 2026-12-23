"""Native course list and form layered over the garden."""

from ursina import Entity, InputField, camera, color, destroy

from core.models import Course, validate_course
from core.storage import SPECIES
from core.time_mapping import format_time, parse_time
from ui.hud import ACTION, DAYS, FIELD, MUTED, PANEL, button, rect, text

ALERT = color.rgb32(246, 181, 118)
PAGE_SIZE = 5


class CourseEditor:
    def __init__(self, store, on_change):
        self.store = store
        self.on_change = on_change
        self.root = Entity(parent=camera.ui, enabled=False, z=-.30)
        self.day = self.form_day = self.page = 0
        self.course_id = None
        self.confirm_delete = False
        self.warning_for = None
        self.rows = []
        rect(self.root, 0, 0, .94, .79, PANEL)
        rect(self.root, 0, .394, .94, .002, color.rgb32(111, 158, 140))
        text(self.root, 'Courses', -.424, .335, 1.75, serif=True)
        button(self.root, '×', .414, .340, .054, self.close, size=1.14)
        rect(self.root, -.147, -.025, .001, .60)
        self.day_label = text(self.root, '', -.284, .237, .95, align=0)
        button(self.root, '‹', -.414, .237, .044, lambda: self.move_day(-1))
        button(self.root, '›', -.172, .237, .044, lambda: self.move_day(1))
        self.pagination = text(self.root, '', -.293, -.204, .70, MUTED, align=0)
        button(self.root, '‹', -.414, -.204, .044, lambda: self.move_page(-1))
        button(self.root, '›', -.172, -.204, .044, lambda: self.move_page(1))
        button(self.root, '+ New course', -.291, -.305, .254, self.new)

        self.form_title = text(self.root, '', -.114, .249, 1.17, serif=True)
        self.fields = {}
        self.field('name', 'Course name', -.115, .175, .320, 24)
        self.field('code', 'Code', .225, .175, .209, 14)
        self.field('start', 'Start · HH:MM', -.115, .094, .126, 5)
        self.field('end', 'End · HH:MM', .027, .094, .126, 5)
        text(self.root, 'Day', .174, .119, .69, MUTED)
        self.day_button = button(self.root, 'Monday', .305, .078, .261, self.cycle_form_day, height=.042, tint=FIELD)
        self.field('room', 'Room', -.115, .012, .258, 18)
        self.field('instructor', 'Instructor', .164, .012, .270, 19)
        self.field('notes', 'Notes', -.115, -.070, .549, 41)
        self.field('color', 'Color · #RRGGBB', -.115, -.151, .172, 7)
        text(self.root, 'Flower species', .078, -.126, .69, MUTED)
        self.species_button = button(self.root, 'Cosmos', .255, -.166, .354, self.cycle_species, height=.042, tint=FIELD)
        self.feedback = text(self.root, '', -.115, -.234, .70, ALERT)
        self.delete = button(self.root, 'Delete', -.043, -.305, .144, self.remove)
        self.save = button(self.root, 'Save course', .332, -.305, .204, self.submit, tint=ACTION)
        fields = list(self.fields.values())
        for current, following in zip(fields, fields[1:]):
            current.next_field = following

    def field(self, key, title, left, y, width, limit):
        text(self.root, title, left, y + .025, .69, MUTED)
        field = InputField(parent=self.root, x=left + width / 2, y=y - .016,
                           scale=(width, .042), shader=None, color=FIELD,
                           pressed_color=FIELD,
                           character_limit=limit)
        field.text_field.scale *= .64
        field.highlight_color = color.rgb32(37, 67, 57)
        self.fields[key] = field

    def open(self, day):
        self.day, self.page = day, 0
        self.root.enabled = True
        self.refresh()
        self.new()

    def close(self):
        for field in self.fields.values():
            field.active = False
        self.root.enabled = False

    def adjust(self):
        self.root.scale = min(1, camera.aspect_ratio / 1.03)

    def move_day(self, step):
        self.day = (self.day + step) % 7
        self.page = 0
        self.refresh()
        self.new()

    def move_page(self, step):
        pages = max(1, (len(self.store.for_day(self.day)) + PAGE_SIZE - 1) // PAGE_SIZE)
        self.page = min(pages - 1, max(0, self.page + step))
        self.refresh()

    def refresh(self):
        for row in self.rows:
            destroy(row)
        self.rows.clear()
        courses = self.store.for_day(self.day)
        pages = max(1, (len(courses) + PAGE_SIZE - 1) // PAGE_SIZE)
        self.page = min(self.page, pages - 1)
        self.day_label.text = DAYS[self.day]
        self.pagination.text = f'{self.page + 1} / {pages}'
        for index, course in enumerate(courses[self.page * PAGE_SIZE:(self.page + 1) * PAGE_SIZE]):
            title = course.name if len(course.name) <= 24 else course.name[:23] + '…'
            y = .171 - index * .065
            row = button(self.root, '', -.291, y, .274,
                         lambda course=course: self.edit(course), height=.052)
            label = text(self.root, f'{format_time(course.start)}  {title}',
                         -.414, y, .64)
            label.scale = min(.76,.24/max(.01,label.width))
            label.z = -.07
            self.rows.extend((row, label))
        if not courses:
            self.rows.append(text(self.root, 'No courses', -.411, .162, .80, MUTED))

    def new(self):
        self.edit(Course(None, self.day, '', '', 540, 600, '', '', '', (190, 125, 179), 'cosmos'))

    def edit(self, course):
        self.course_id = course.id
        self.form_day = course.weekday
        self.species = course.species
        self.form_title.text = 'Edit course' if course.id is not None else 'New course'
        self.delete.enabled = course.id is not None
        self.delete.text = 'Delete'
        self.confirm_delete = False
        self.warning_for = None
        self.save.text = 'Save course'
        self.feedback.text = ''
        self.day_button.text = DAYS[self.form_day]
        self.species_button.text = self.species.title()
        values = {'name': course.name, 'code': course.code, 'start': format_time(course.start),
                  'end': format_time(course.end), 'room': course.room,
                  'instructor': course.instructor, 'notes': course.notes,
                  'color': '#' + ''.join(f'{channel:02X}' for channel in course.color)}
        for key, value in values.items():
            self.fields[key].active = False
            self.fields[key].text = value

    def cycle_form_day(self):
        self.form_day = (self.form_day + 1) % 7
        self.day_button.text = DAYS[self.form_day]

    def cycle_species(self):
        self.species = SPECIES[(SPECIES.index(self.species) + 1) % len(SPECIES)]
        self.species_button.text = self.species.title()

    def draft(self):
        fields = {key: field.text.strip() for key, field in self.fields.items()}
        rgb = fields['color'].removeprefix('#')
        if len(rgb) != 6 or any(value not in '0123456789abcdefABCDEF' for value in rgb):
            raise ValueError('Use six hexadecimal digits for the color')
        tint = tuple(int(rgb[i:i + 2], 16) for i in (0, 2, 4))
        return Course(self.course_id, self.form_day, fields['name'], fields['code'],
                      parse_time(fields['start']), parse_time(fields['end']),
                      fields['room'], fields['instructor'], fields['notes'], tint, self.species)

    def submit(self):
        try:
            course = self.draft()
            validate_course(course)
            overlaps = self.store.overlaps(course)
            if overlaps and self.warning_for != course:
                self.warning_for = course
                self.feedback.text = f'Overlaps {len(overlaps)} course(s). The garden will use separate beds.'
                self.save.text = 'Save anyway'
                return
            saved = self.store.save_course(course)
        except (OSError, ValueError) as error:
            self.warning_for = None
            self.save.text = 'Save course'
            self.feedback.text = str(error)
            return
        self.day, self.page = saved.weekday, 0
        self.refresh()
        self.edit(saved)
        self.feedback.text = 'Course saved.'
        self.on_change(saved.weekday)

    def remove(self):
        if self.course_id is None:
            return
        if not self.confirm_delete:
            self.confirm_delete = True
            self.delete.text = 'Confirm'
            self.feedback.text = 'Click Confirm to delete this course.'
            return
        try:
            self.store.delete_course(self.course_id)
        except OSError as error:
            self.feedback.text = str(error)
            return
        self.refresh()
        self.new()
        self.feedback.text = 'Course deleted.'
        self.on_change(self.day)
