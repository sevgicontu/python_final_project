from core.weekly_analytics import workload_heatmap
from core.week_layout import week_bounds
from ui.hud import ACTION

from ui import botanical_art
from panda3d.core import TransparencyAttrib

from core.weekly_analytics import find_free_slots
from core.time_mapping import format_time
from core.weekly_analytics import course_distribution
from ursina import Entity, camera, color, destroy

from core.weekly_analytics import (
    weekly_stats,
    busiest_days
)

from ui.hud import (
    DAYS, INK, MUTED, PANEL, FIELD,
    button, rect, text
)


SAGE = color.rgb32(139, 179, 155)
GOLD = color.rgb32(215, 185, 128)


def format_duration(minutes):
    hours, remainder = divmod(minutes, 60)
    return f"{hours}h {remainder:02d}m"


class AnalyticsPanel:

    def __init__(self, app):
        self.app = app

        self.root = Entity(
            parent=camera.ui,
            enabled=False,
            z=-.16
        )

        self.canvas = None
        self.tab = "Overview"
        self.distribution_page = 0

        self.free_day = 0
        self.free_duration = 60
        self.free_page = 0

    def open(self):
        self.root.enabled = True
        self.draw()

    def close(self):
        self.root.enabled = False

    def draw(self):

        if self.canvas is not None:
            destroy(self.canvas)

        self.canvas = Entity(parent=self.root)

        cover = rect(
            self.canvas, 0, 0,
            camera.aspect_ratio, 1,
            color.rgba32(3, 9, 12, 190)
        )

        cover.collider = 'box'
        cover.z = .01

        panel = Entity(
            parent=self.canvas,
            scale=min(1, camera.aspect_ratio / 1.2)
        )

        rect(panel, 0, 0, 1.12, .88, PANEL)

        text(
            panel, 'Weekly Insights',
            -.51, .37, 1.75,
            serif=True
        )

        button(
            panel, 'X', .49, .37,
            .075, self.close
        )

        stats = weekly_stats(self.app.store.courses)

        tabs = ["Overview", "Heatmap", "Distribution", "Free time"]
        for i, name in enumerate(tabs):
            button(
                panel, name,
                -.075 + i * .14, .37, .13,
                lambda selected=name: self.select_tab(selected),
                size=.72,
                tint=ACTION if self.tab == name else FIELD
            )

        if self.tab == "Overview":
            self.draw_summary(panel, stats)
            self.draw_workload(panel, stats)
            self.draw_insights(panel, stats)

        elif self.tab == "Heatmap":
            self.draw_heatmap(panel)

        elif self.tab == "Distribution":
            self.draw_distribution(panel)

        elif self.tab == "Free time":
            self.draw_free_time(panel)

    def draw_summary(self, panel, stats):

        cards = [
            (
                format_duration(stats["total_busy_minutes"]),
                "Class time"
            ),
            (
                str(stats["total_sessions"]),
                "Class sessions"
            ),
            (
                format_duration(stats["total_break_minutes"]),
                "Between-class breaks"
            ),
            (
                str(stats["free_days"]),
                "Free days"
            )
        ]

        for i, (value, label) in enumerate(cards):

            x = -.405 + i * .27

            rect(panel, x, .245, .25, .145, FIELD)

            text(
                panel, value,
                x - .108, .27,
                1.30, SAGE
            )

            text(
                panel, label,
                x - .108, .217,
                .62, MUTED
            )

    def draw_workload(self, panel, stats):

        text(
            panel, 'Daily Workload',
            -.51, .13, 1.10,
            serif=True
        )

        maximum = max(
            1,
            max(
                day["busy_minutes"]
                for day in stats["daily"]
            )
        )

        for i, day in enumerate(stats["daily"]):

            y = .067 - i * .049
            minutes = day["busy_minutes"]

            text(
                panel, DAYS[i],
                -.51, y, .78
            )

            rect(
                panel, .02, y,
                .62, .025, FIELD
            )

            width = .62 * minutes / maximum

            if width > 0:

                tint = GOLD if minutes == maximum else SAGE

                rect(
                    panel,
                    -.29 + width / 2,
                    y, width, .025, tint
                ).z = -.005

            text(
                panel,
                format_duration(minutes),
                .43, y, .76,
                MUTED, align=0
            )

    def draw_insights(self, panel, stats):

        busiest = busiest_days(self.app.store.courses)

        if busiest:
            names = ", ".join(
                DAYS[day["day"]][:3]
                for day in busiest
            )
            message = (
                f"Busiest: {names} - "
                f"{format_duration(busiest[0]['busy_minutes'])}"
            )
        else:
            message = "No scheduled classes"

        text(
            panel, message,
            -.51, -.325, .84, GOLD
        )

        text(
            panel,
            f"Longest break: "
            f"{format_duration(stats['longest_break'])}",
            -.51, -.375, .84, SAGE
        )

    def select_tab(self, name):
        self.tab = name
        self.draw()

    def draw_heatmap(self, panel):

        courses = self.app.store.courses

        start, end = week_bounds(courses)

        start_hour = start // 60
        end_hour = end // 60

        data = workload_heatmap(
            courses, start_hour, end_hour
        )

        palette = [
            FIELD,
            color.rgb32(69, 110, 92),
            color.rgb32(105, 151, 121),
            SAGE
        ]

        text(
            panel, 'Weekly Workload Heatmap',
            -.51, .27, 1.25, serif=True
        )

        columns = end_hour - start_hour
        cell_width = .83 / columns

        label_step = max(1, (columns + 9) // 10)

        for i in range(columns):

            x = -.34 + (i + .5) * cell_width

            if i % label_step == 0:
                text(
                    panel, f'{start_hour + i:02d}:00',
                    x, .205, .59, MUTED, align=0
                )

        for day in range(7):

            y = .14 - day * .064

            text(
                panel, DAYS[day],
                -.51, y, .78
            )

            for i, minutes in enumerate(data[day]):

                x = -.34 + (i + .5) * cell_width

                if minutes == 0:
                    tint = palette[0]
                elif minutes <= 30:
                    tint = palette[1]
                elif minutes < 60:
                    tint = palette[2]
                else:
                    tint = palette[3]

                rect(
                    panel, x, y,
                    cell_width * .90, .052, tint
                ).z = -.005

        labels = [
            "Free", "1-30 min",
            "31-59 min", "60 min"
        ]

        for i, label in enumerate(labels):

            x = -.48 + i * .25

            rect(
                panel, x, -.35,
                .035, .035, palette[i]
            )

            text(
                panel, label,
                x + .027, -.35, .68, MUTED
            )        



    def change_distribution_page(self, step):
        self.distribution_page += step
        self.draw()

    def draw_distribution(self, panel):

        courses = self.app.store.courses
        data = course_distribution(courses)

        text(
            panel, 'Course Distribution',
            -.51, .27, 1.25, serif=True
        )

        if not data:
            text(
                panel, 'No courses scheduled.',
                0, 0, 1.0, MUTED, align=0
            )
            return

        total = sum(item["minutes"] for item in data)
        maximum = max(item["minutes"] for item in data)

        visuals = {
            course.code.strip().casefold(): course
            for course in courses
        }

        page_size = 6
        pages = (len(data) + page_size - 1) // page_size

        self.distribution_page = max(
            0, min(self.distribution_page, pages - 1)
        )

        start = self.distribution_page * page_size

        visible = data[start:start + page_size]

        for i, item in enumerate(visible):

            y = .15 - i * .07

            minutes = item["minutes"]
            share = minutes / total * 100

            course = visuals[item["code"].strip().casefold()]

            tint = color.rgb32(*(
                int(base + channel * .32)
                for base, channel in zip(
                    (14, 23, 28), course.color
                )
            ))
            label = text(
                panel, item["name"],
                -.51, y + .012, .82
            )

            if label.width > .31:
                label.scale *= .31 / label.width

            text(
                panel, item["code"],
                -.51, y - .017, .61, MUTED
            )

            rect(
                panel, .06, y,
                .38, .047, FIELD
            )

            width = .38 * minutes / maximum

            rect(
                panel, -.13 + width / 2, y,
                width, .047, tint
            ).z = -.005

            flower_texture = botanical_art.flower_stamp(
                course.species,
                course.color
            )

            count = max(1, int(width / .045))
            spacing = width / count

            flower_width = min(.038, spacing * .92)
            flower_height = flower_width * 1.1

            for j in range(count):

                flower_x = -.13 + (j + .5) * spacing

                stamp = rect(
                    panel, flower_x, y,
                    flower_width, flower_height,
                    color.white
                )

                stamp.texture = flower_texture
                stamp.z = -.012

                stamp.setTransparency(
                    TransparencyAttrib.MAlpha
                )

            text(
                panel,
                f'{format_duration(minutes)} | {share:.1f}%',
                .40, y, .68, MUTED, align=0
            )

        text(
            panel, f'{self.distribution_page + 1} / {pages}',
            0, -.35, .8, MUTED, align=0
        )

        if self.distribution_page > 0:
            button(
                panel, 'Previous', -.24, -.35, .17,
                lambda: self.change_distribution_page(-1)
            )

        if self.distribution_page < pages - 1:
            button(
                panel, 'Next', .24, -.35, .17,
                lambda: self.change_distribution_page(1)
            )



    def select_free_day(self, day):
        self.free_day = day
        self.free_page = 0
        self.draw()

    def select_free_duration(self, duration):
        self.free_duration = duration
        self.free_page = 0
        self.draw()

    def change_free_page(self, step):
        self.free_page += step
        self.draw()

    def draw_free_time(self, panel):

        text(
            panel, 'Free Time Finder',
            -.51, .27, 1.25, serif=True
        )

        text(
            panel, '08:00 - 18:00',
            .49, .27, .78, MUTED, align=.5
        )

        for i in range(7):

            button(
                panel, DAYS[i][:3],
                -.45 + i * .15, .195, .135,
                lambda day=i: self.select_free_day(day),
                height=.043,
                tint=ACTION if self.free_day == i else FIELD
            )

        text(
            panel, 'Minimum free time:',
            -.51, .115, .75, MUTED
        )

        for i, duration in enumerate([30, 60, 90, 120]):

            button(
                panel, f'{duration} min',
                -.10 + i * .16, .115, .14,
                lambda d=duration: self.select_free_duration(d),
                height=.043,
                tint=ACTION if self.free_duration == duration else FIELD
            )

        slots = find_free_slots(
            self.app.store.courses,
            self.free_day,
            minimum=self.free_duration
        )

        if not slots:
            text(
                panel,
                'No matching free time available.',
                0, -.10, .9, MUTED, align=0
            )
            return

        page_size = 5
        pages = (len(slots) + page_size - 1) // page_size

        self.free_page = max(
            0, min(self.free_page, pages - 1)
        )

        start_index = self.free_page * page_size
        visible = slots[start_index:start_index + page_size]

        for i, (start, end) in enumerate(visible):

            y = .035 - i * .066

            rect(
                panel, 0, y,
                .98, .052, FIELD
            )

            text(
                panel,
                f'{format_time(start)} - {format_time(end)}',
                -.45, y, .9, INK
            )

            text(
                panel,
                format_duration(end - start),
                .40, y, .9, SAGE, align=0
            )

        text(
            panel, f'{self.free_page + 1} / {pages}',
            0, -.35, .8, MUTED, align=0
        )

        if self.free_page > 0:
            button(
                panel, 'Previous', -.24, -.35, .17,
                lambda: self.change_free_page(-1)
            )

        if self.free_page < pages - 1:
            button(
                panel, 'Next', .24, -.35, .17,
                lambda: self.change_free_page(1)
            )