"""An interactive weekly timetable in the garden's nocturnal palette."""

from datetime import date

from panda3d.core import TextNode, TransparencyAttrib
from ursina import Entity, camera, color, destroy, mouse
from core.drag_drop import snap_time, propose_move

from core.time_mapping import format_time
from core.week_layout import day_blocks, week_bounds
from ui import botanical_art
from ui.hud import DAYS, INK, MUTED, button, rect, text
from ui.analytics_panel import AnalyticsPanel

LINE = color.rgba32(185, 199, 200, 57)
ACCENT = color.rgb32(217, 200, 236)
TOP = .282
BOTTOM = -.403


def time_y(minutes, start, end, top, bottom):
    """Project a minute value onto the vertical axis of the grid."""
    return top - (top - bottom) * (minutes - start) / (end - start)


def wrap_words(value, width, measure):
    """Wrap by words when possible and by characters for very narrow lanes."""
    if width <= 0:
        return []
    lines = []
    current = ''
    for word in value.split():
        candidate = f'{current} {word}' if current else word
        if measure(candidate) <= width:
            current = candidate
            continue
        if current:
            lines.append(current)
            current = ''
        for char in word:
            if current and measure(current + char) > width:
                lines.append(current)
                current = ''
            if measure(char) > width:
                return []
            current += char
    if current:
        lines.append(current)
    return lines


def fit_name(value, width, height, measure):
    """Return a font size and full name lines fitting within a card's label area."""
    longest_word = max((measure(word) for word in value.split()), default=0)
    split_fit = None
    for size in (1.12, 1.03, .94, .86, .78, .70, .63, .56):
        em = .025 * size
        lines = wrap_words(value, width / em, measure)
        if lines and len(lines) * .98 * em <= height:
            if longest_word * em <= width:
                return size, lines
            if split_fit is None:
                split_fit = size, lines
    return split_fit


def artwork(parent, texture, x, y, width, height, z, tint=color.white):
    panel = rect(parent, x, y, width, height, tint)
    panel.texture = texture
    panel.z = z
    panel.setTransparency(TransparencyAttrib.MAlpha)
    return panel


class WeekView:
    def __init__(self, app):
        self.app = app
        self.root = Entity(parent=camera.ui, enabled=False, z=-.005)
        self.canvas = None
        self.aspect = None
        self.cards = {}
        self.card_labels = {}
        self.day_headers = {}
        self.back = None
        self.agenda = None
        self.drag_course = None
        self.drag_origin = None
        self.drag_target = None
        self.dragging = False
        self.drag_preview = None
        self.drag_note = None

        self.analytics_panel = AnalyticsPanel(self.app)

    def show(self):
        self.root.enabled = True
        self.draw()

    def resize(self):
        if self.root.enabled and abs(camera.aspect_ratio - self.aspect) > .002:
            self.draw()

    def draw(self):
        self.cancel_drag()

        if self.canvas is not None:
            destroy(self.canvas)
        self.canvas = Entity(parent=self.root)
        self.cards.clear()
        self.card_labels.clear()
        self.day_headers.clear()
        self.agenda = None
        self.aspect = camera.aspect_ratio
        from garden.friends import portrait
        from ui.hud import ACTION, FIELD
        p = self.canvas
        a = self.aspect
        wide = a >= 1.33
        left, right = -.5*a+.055, .5*a-.055
        grid = left + (.196 if wide else .162)
        start,end = week_bounds(self.app.store.courses)
        today = date.today().weekday()
        big = self.app.store.settings.readable
        artwork(p,botanical_art.night_paper(),0,0,a+.04,1.04,.025)
        artwork(p,botanical_art.tableau_frame(),0,0,a,1,.015)
        text(p,'Weekly garden',left+a*.115,.424,2.26 if wide else 1.75,serif=True)
        self.back = button(p,'Garden',right-.063,.425,.126,self.app.show_garden,tint=ACTION)
        button(p,'Courses',right-.204,.425,.126,self.app.open_editor,tint=FIELD)
        self.social = button(p,'Picnic',right-.345,.425,.126,self.app.open_social,tint=FIELD)
        button(p,'Analytics',right-.486,.425,.126,self.open_analytics,tint=FIELD)

        def x_at(m):
            return grid+(right-grid)*(m-start)/(end-start)
        top = .287
        row = .094
        bottom = top-7*row
        self.grid_left = grid
        self.grid_right = right
        self.grid_top = top
        self.grid_bottom = bottom
        self.row_height = row
        self.time_start = start
        self.time_end = end

        rect(p,0,.365,right-left,.001,LINE)
        self.drag_note = text(
            p, '', 0, .381, .72, MUTED, align=0
        )

        self.agenda_button = button(p,'Agenda',(left+grid)/2-.017,.326,grid-left-.05,
                                    self.open_agenda,height=.042,tint=FIELD)
        step = 120 if (right-grid)*60/(end-start)<.085 else 60
        for t in range(start,end+1,60):
            x = x_at(t)
            rect(p,x,(top+bottom)/2,.001,top-bottom,LINE).z = -.014
            if (t-start)%step==0:
                text(p,format_time(t),x,.323,.79 if big else .68,INK if big else MUTED,align=0,clock=True)
        self.measure_name = TextNode('name')
        probe = text(p)
        self.measure_name.setFont(probe.font)
        destroy(probe)
        inv = self.app.book.invite
        for day in range(7):
            y = top-(day+.5)*row
            current = day==today
            rect(p,0,y+row/2,right-left,.001,LINE).z = -.014
            if current:
                rect(p,0,y,right-left,row,color.rgba32(199,170,255,31)).z = -.008
                rect(p,left,y,.004,row*.86,ACCENT).z = -.02
            self.day_headers[day] = button(p,'',(left+grid)/2,y,grid-left-.013,
                lambda d=day:self.app.show_garden(d),height=row-.01,
                tint=color.rgb32(53,48,70) if current else color.rgba32(16,37,36,180))
            size = (1.16 if wide else .96) + (.07 if big else 0)
            text(p,DAYS[day],left+.016,y+(.012 if current else 0),size,
                 ACCENT if current else INK,serif=True).z=-.056
            if current:
                text(p,'T O D A Y',left+.017,y-.018,.59,ACCENT).z=-.056
            courses = self.app.store.for_day(day)
            if not courses:
                text(p,'A quiet walk',grid+.026,y,.92,MUTED,serif=True)
            for block in day_blocks(courses):
                c = block.course
                lane = row/block.lanes
                self.card(c,x_at(c.start),x_at(c.end),y+row/2-lane*(block.lane+.5),lane,big)
        rect(p,0,bottom,right-left,.001,LINE)
        # A miniature cast, kept outside the time grid even on a full weekend.
        for i,kind in enumerate(('Butterfly','Cat','Rabbit')):
            portrait(p,kind,left+.104+.091*i,-.43,.081 if i!=2 else .097)
        if inv and inv.confirmed:
            self.visit = button(p,'Picnic   /   '+DAYS[inv.day]+'   '+format_time(inv.start),
                   .076,-.432,.361,self.app.go_picnic,tint=ACTION)
        else:
            text(p,'Select a day to walk or a class for details.',left+.36,-.43,
                 .87 if wide else .69,INK if big else MUTED)
        button(p,'Settings',right-.091,-.432,.138,self.app.open_settings,tint=FIELD)

    def card(self,c,x1,x2,y,height,big):
        width = x2-x1
        pad = min(.003,width*.04)
        fill = color.rgb32(*(int(base+k*.32) for base,k in zip((14,23,28),c.color)))
        hit = button(self.canvas,'',(x1+x2)/2,y,width-2*pad,lambda:self.app.inspect_course(c),
                     height=height*.86,tint=fill)
        hit.highlight_color = color.rgb32(*(int(26+k*.44) for k in c.color))
        self.cards[c.id] = hit
        self.card_labels[c.id] = []
        rect(self.canvas,x1+pad+.002,y,min(width*.22,.004),height*.81,color.rgb32(*c.color)).z=-.05
        left = x1+.014
        room = width-.024
        if width > .235 and height>.075:
            artwork(self.canvas,botanical_art.flower_stamp(c.species,c.color),
                    x2-.03,y-.012,.048,.053,-.05)
            room -= .044
        full = height>.072 and room>.127
        fit = fit_name(c.name,room,height*.54 if full else height*.77,self.measure_name.calcWidth)
        if fit is None or fit[0]<.66:
            fit = fit_name(c.code,room,height*.68,self.measure_name.calcWidth)
            full = False
        if not fit:
            return
        size,lines = fit
        size = min(size,1.02 if big else .91)
        for j,line in enumerate(lines):
            yy = y+(.013 if full else 0)+((len(lines)-1)/2-j)*size*.025
            label = text(self.canvas,line,left,yy,size,color.white if big else INK)
            label.z = -.056
            self.card_labels[c.id].append(label)
        if full:
            value = format_time(c.start)+' – '+format_time(c.end)
            text(self.canvas,value,left,y-.024,min(room/.195,.75 if big else .65),
                 INK if big else color.rgb32(212,224,217),clock=True).z=-.056

    def begin_drag(self):
        if self.agenda is not None:
            return

        for course in self.app.store.courses:
            if mouse.hovered_entity is self.cards.get(course.id):
                self.drag_course = course
                self.drag_origin = (mouse.x, mouse.y)
                self.dragging = False
                self.drag_target = None
                return

    def update_drag(self):
        if self.drag_course is None:
            return

        dx = mouse.x - self.drag_origin[0]
        dy = mouse.y - self.drag_origin[1]

        if not self.dragging:
            if abs(dx) < .012 and abs(dy) < .012:
                return

            self.dragging = True
            self.app.close_course()

        course = self.drag_course
        self.drag_target = None

        if not (
            self.grid_left <= mouse.x <= self.grid_right
            and self.grid_bottom < mouse.y <= self.grid_top
        ):
            if self.drag_preview is not None:
                self.drag_preview.enabled = False

            self.drag_note.text = 'Drop inside the timetable.'
            return

        day = int(
            (self.grid_top - mouse.y) / self.row_height
        )

        time_span = self.time_end - self.time_start
        grid_width = self.grid_right - self.grid_left

        minute_offset = dx * time_span / grid_width

        new_start = snap_time(course.start + minute_offset)
        duration = course.end - course.start
        new_end = new_start + duration

        if new_start < self.time_start or new_end > self.time_end:
            if self.drag_preview is not None:
                self.drag_preview.enabled = False

            self.drag_note.text = 'Outside the timetable range.'
            return

        try:
            self.drag_target = propose_move(
                course,
                day,
                new_start,
                self.app.store.courses
            )

            preview_color = color.rgba32(120, 190, 145, 190)

            self.drag_note.text = (
                f'{DAYS[day]} | '
                f'{format_time(new_start)} - '
                f'{format_time(new_end)}'
            )

        except ValueError as error:
            preview_color = color.rgba32(220, 90, 90, 190)
            self.drag_note.text = str(error)

        x = self.grid_left + (
            (new_start + duration / 2 - self.time_start)
            / time_span
        ) * grid_width

        y = self.grid_top - (day + .5) * self.row_height

        width = duration / time_span * grid_width
        height = self.row_height * .82

        if self.drag_preview is None:
            self.drag_preview = rect(
                self.canvas, x, y,
                width, height, preview_color
            )

            self.drag_preview.z = -.08

        self.drag_preview.enabled = True
        self.drag_preview.x = x
        self.drag_preview.y = y
        self.drag_preview.scale = (width, height, 1)
        self.drag_preview.color = preview_color

    def cancel_drag(self):
        if self.drag_preview is not None:
            destroy(self.drag_preview)

        self.drag_preview = None
        self.drag_course = None
        self.drag_origin = None
        self.drag_target = None
        self.dragging = False

        if self.drag_note is not None:
            self.drag_note.text = ''
    def finish_drag(self):
        if self.drag_course is None:
            return

        self.update_drag()

        original = self.drag_course
        target = self.drag_target
        was_dragging = self.dragging
        message = self.drag_note.text

        self.cancel_drag()

        if not was_dragging:
            return

        if target is None:
            self.drag_note.text = message
            return

        if target == original:
            return

        try:
            self.app.store.save_course(target)
        except (OSError, ValueError) as error:
            self.drag_note.text = str(error)
            return

        self.app.apply_courses(target.weekday)
        self.drag_note.text = 'Course successfully moved!'   

    def open_analytics(self):
        self.cancel_drag()
        self.app.close_course()
        self.close_agenda()
        self.analytics_panel.open()
             
    def close_agenda(self):
        if self.agenda:
            destroy(self.agenda)
            self.agenda = None

    def open_agenda(self, page=0):
        from ui.hud import FIELD, PANEL
        self.app.close_course()
        self.close_agenda()
        panel = self.agenda = Entity(parent=self.canvas,z=-.072)
        # Keep the entire list clickable, including events shorter than a pixel.
        cover = rect(panel,0,0,self.aspect,1,color.rgba32(3,9,12,155))
        cover.collider = 'box'
        rect(panel,0,0,.88,.78,PANEL).z=-.001
        text(panel,'Course agenda',-.39,.321,1.54,serif=True)
        button(panel,'×',.39,.32,.048,self.close_agenda)
        courses = [c for d in range(7) for c in self.app.store.for_day(d)]
        pages = max(1,(len(courses)+7)//8)
        self.agenda_rows = []
        for index,c in enumerate(courses[page*8:(page+1)*8]):
            y = .236-.066*index
            hit = button(panel,'',0,y,.8,lambda item=c:self.agenda_course(item),height=.057,tint=FIELD)
            self.agenda_rows.append(hit)
            rect(panel,-.397,y,.005,.055,color.rgb32(*c.color)).z=-.052
            text(panel,DAYS[c.weekday][:3],-.373,y,.83).z=-.055
            text(panel,format_time(c.start)+' – '+format_time(c.end),-.303,y,.81,clock=True).z=-.055
            title = text(panel,c.name,-.103,y,.93)
            title.z=-.055
            if title.width>.48:
                title.scale *= .48/title.width
        if not courses:
            text(panel,'No courses this week',0,0,1.,align=0)
        text(panel,f'{page+1} / {pages}',0,-.307,.9,align=0)
        if page:
            button(panel,'Previous',-.278,-.31,.19,lambda:self.open_agenda(page-1))
        if page+1<pages:
            button(panel,'Next',.278,-.31,.19,lambda:self.open_agenda(page+1))

    def agenda_course(self,course):
        self.close_agenda()
        self.app.inspect_course(course)
