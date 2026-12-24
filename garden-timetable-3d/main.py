"""Run Garden Timetable with a single Ursina/Panda3D render loop."""

from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter
from statistics import median
from tempfile import TemporaryDirectory

from panda3d.core import Filename, WindowProperties, loadPrcFileData

ROOT = Path(__file__).resolve().parent
from core.storage import QUALITIES, Timetable


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--monday', action='store_true', help='Open the Monday sample garden.')
    parser.add_argument('--week', action='store_true', help='Open the weekly timetable directly.')
    parser.add_argument('--quality', choices=QUALITIES)
    parser.add_argument('--store', type=Path, default=ROOT / 'data/timetable.json')
    parser.add_argument('--preview-dir', type=Path,
                        help='Capture an automated Monday walkthrough and exit.')
    parser.add_argument('--snapshot-dir', type=Path,
                        help='Check startup with a copy of the selected timetable, capture and exit.')
    args = parser.parse_args()
    if args.preview_dir and args.snapshot_dir:
        parser.error('Choose either --snapshot-dir or --preview-dir')
    loadPrcFileData('', 'framebuffer-multisample 1\nmultisamples 4\nwin-size 1440 900')

    from ursina import application, Ursina, Entity, camera, color, destroy, mouse, scene, time, window
    from core.week_path import WeekPath, opening_day
    from core.picnic import Picnic
    from garden.lights import Fireflies, entrances
    from garden.friends import Visitors
    from garden.sound import Soundscape
    from ui.social import Social
    from ui.hud import configure_fonts
    from garden.camera import Walker
    from garden.environment import build_environment
    from garden.flowers import build_bed
    from garden.interaction import BedSelection, pick_course
    from garden.path import GardenPath
    from garden.sky import build_sky
    from ui.course_details import CourseDetails
    from ui.hud import Hud, rect
    from ui.week_view import WeekView
    from ui.course_editor import CourseEditor
    from ui.settings import SettingsPanel

    Entity.default_shader = None
    app = Ursina(title='Garden Timetable', borderless=False, fullscreen=False, development_mode=False,
                 icon=Filename.from_os_specific(str(application.internal_textures_folder / 'ursina.ico')),
                 size=(1440, 900), vsync=True)
    configure_fonts()
    if args.preview_dir or args.snapshot_dir:
        mouse.enabled = False
    camera.ui.setShaderOff(100)
    window.color = color.rgb32(9, 18, 22)
    camera.fov = 70
    camera.clip_plane_far = 150
    scene.fog_color = color.rgb32(14, 31, 37)
    scene.fog_density = (16, 57)

    class Garden(Entity):
        def __init__(self, store):
            super().__init__()
            self.store = store
            self.weekday = opening_day(args.monday or bool(args.preview_dir))
            self.quality = args.quality or store.settings.quality
            self.world = None
            self.selected = None
            self.sky = build_sky()
            self.book = Picnic(store)
            self.social = Social(self)
            self.sound = Soundscape()
            self.hud = Hud(self)
            self.week_view = WeekView(self)
            self.modal_scrim = rect(camera.ui, 0, 0, camera.aspect_ratio, 1, color.rgba32(0, 0, 0, 64))
            self.modal_scrim.z = -.20
            self.modal_scrim.collider = 'box'
            self.modal_scrim.enabled = False
            self.details = CourseDetails(self.close_course)
            self.editor = CourseEditor(store, self.apply_courses)
            self.settings_panel = SettingsPanel(self.apply_settings)
            self.elapsed = 0.0
            self.metrics = []
            self.preview_start = None
            self.preview_changed = 0.0
            self.preview_stage = 0
            self.rebuild()
            if args.week and not args.preview_dir:
                self.show_week()

        def rebuild(self, offset=0.):
            self.close_course()
            if self.world is not None:
                destroy(self.world)
            self.week = WeekPath(self.store.courses)
            self.world = Entity(enabled=not self.week_view.root.enabled)
            self.picking = Entity(parent=self.world)
            self.path = GardenPath(self.week.length)
            self.path.clearings = [p.picnic for p in self.week.sections]
            self.landscape = Entity(parent=self.world)
            build_environment(self.landscape, self.path, self.quality)
            entrances(self.world, self.path, self.week)
            self.groups = []
            self.areas = []
            for part in self.week.sections:
                for bed in part.beds:
                    flowers = build_bed(self.world, self.path, bed, self.quality)
                    self.groups.append(flowers)
                    self.areas.append(BedSelection(self.picking,self.path,bed,flowers))
            self.walker = Walker(self.path)
            self.swarm = Fireflies(self.world,self.path)
            self.visitors = Visitors(self.world,self.path)
            self.jump(self.weekday,offset)
            self.style()

        def style(self):
            cfg = self.store.settings
            tint, fog = {'Moonlight':((.91,1.,1.09),(14,31,43)),
                         'Twilight':((1.18,.88,1.23),(43,26,60)),
                         'Jade':((.78,1.16,.91),(13,49,40))}[cfg.theme]
            self.landscape.setColorScale(*tint,1)
            self.sky.setColorScale(*tint,1)
            scene.fog_color = color.rgb32(*fog)
            for flowers in self.groups:
                flowers.gain = {'Soft':.9,'Bright':1.15,'Radiant':1.38}[cfg.petals]
                flowers.set_selected(False)
            self.sound.set(cfg.sound)
            self.swarm.configure(cfg.reduced_motion)
            self.sync_visitors()
            self.details.root.scale = 1.14 if cfg.readable else 1.
            self.update_day()

        def sync_visitors(self):
            self.visitors.configure(self.store.settings.companion,self.week,self.book.invite)

        def update_day(self):
            self.part = self.week.section_at(self.walker.distance)
            self.weekday = self.part.day
            self.beds = self.part.beds
            self.hud.show_day(self.weekday,self.beds,self.part.length,self.part.start)

        def jump(self,day,offset=0.):
            self.close_course()
            self.walker.jump(self.week.entry(day)+min(offset,self.week.sections[day].length-.35))
            self.sky.position = camera.position
            self.update_day()

        def change_day(self, step):
            self.jump((self.weekday + step) % 7)

        def apply_courses(self, weekday):
            self.book.reconcile()
            offset = self.walker.distance-self.part.start if weekday==self.weekday else 0.
            self.weekday = weekday
            self.rebuild(offset)
            if self.week_view.root.enabled:
                self.week_view.draw()

        def apply_settings(self, settings):
            self.store.save_settings(settings)
            if self.quality != settings.quality:
                self.quality = settings.quality
                self.rebuild(self.walker.distance-self.part.start)
            else:
                self.style()
            if self.week_view.root.enabled:
                self.week_view.draw()

        def open_social(self):
            self.close_course()
            self.social.open()

        def go_picnic(self):
            inv = self.book.invite
            if inv and inv.confirmed:
                self.show_garden()
                part = self.week.sections[inv.day]
                self.jump(inv.day,part.picnic-part.start-2.75)
                self.walker.look_yaw = self.walker.yaw = 26
                self.walker.look_pitch = self.walker.pitch = 11
                self.walker.place()

        def show_week(self):
            self.close_course()
            self.week_view.show()
            self.world.enabled = False
            self.sky.enabled = False
            self.hud.root.enabled = False

        def show_garden(self, weekday=None):
            self.week_view.analytics_panel.close()
            self.week_view.cancel_drag()
            self.close_course()
            self.week_view.root.enabled = False
            if weekday is not None:
                self.jump(weekday)
            self.world.enabled = True
            self.sky.enabled = True

        def inspect_course(self, course):
            self.close_course()
            self.details.show(course)

        def open_editor(self):
            self.close_course()
            self.settings_panel.close()
            self.editor.open(self.weekday)

        def open_settings(self):
            self.close_course()
            self.editor.close()
            self.settings_panel.open(self.store.settings)

        def close_course(self):
            if self.selected:
                self.selected.set_selected(False)
                self.selected = None
            self.details.close()

        def select(self, area):
            self.close_course()
            self.selected = area.bed_selection.flowers
            self.selected.set_selected(True)
            self.details.show(area.course)

        def input(self, key):
            if args.preview_dir or args.snapshot_dir:
                return True
            return self.handle_input(key)

        def handle_input(self, key):
            modal = self.social if self.social.root.enabled else (self.editor if self.editor.root.enabled else self.settings_panel)
            if modal.root.enabled:
                if key == 'escape':
                    modal.close()
                    return True
                return
            if self.week_view.root.enabled:

                if self.week_view.analytics_panel.root.enabled:
                    if key == 'escape':
                        self.week_view.analytics_panel.close()
                    return

                if key == 'left mouse down':
                    self.week_view.begin_drag()

                elif key == 'left mouse up':
                    self.week_view.finish_drag()

                elif key == 'escape':
                    if self.week_view.drag_course is not None:
                        self.week_view.cancel_drag()

                    elif self.details.root.enabled:
                        self.close_course()

                    elif self.week_view.agenda:
                        self.week_view.close_agenda()

                    else:
                        self.show_garden()

                return
            if key == 'escape':
                self.close_course()
            elif key in ('scroll up', 'scroll down'):
                self.walker.walk(1.9 if key == 'scroll up' else -1.9)
            elif key in ('left arrow', 'right arrow'):
                self.change_day(-1 if key == 'left arrow' else 1)
            elif key == 'left mouse down':
                if mouse.hovered_entity and mouse.hovered_entity.has_ancestor(camera.ui):
                    return
                if self.details.root.enabled:
                    left = self.details.root.x - .203
                    right = self.details.root.x + .203
                    if left < mouse.x < right and abs(mouse.y - self.details.root.y) < .202:
                        return
                area = pick_course(self.picking)
                if area is not None:
                    self.select(area)

        def update(self):
            self.elapsed += time.dt
            modal = self.editor.root.enabled or self.settings_panel.root.enabled or self.social.root.enabled
            self.modal_scrim.enabled = modal
            self.modal_scrim.scale_x = camera.aspect_ratio
            week_open = self.week_view.root.enabled
            self.hud.root.enabled = not (modal or week_open)
            self.editor.adjust()
            self.details.adjust()
            if week_open:
                self.week_view.resize()

                if not modal:
                    self.week_view.update_drag()
            else:
                self.walker.update(min(time.dt, .08), allow_input=not (args.preview_dir or args.snapshot_dir or modal))
                self.sky.position = camera.position
                d = self.walker.distance
                if self.week.section_at(d) != self.part:
                    self.close_course()
                    self.update_day()
                self.hud.update((d-self.part.start)/self.part.length)
                t = 0 if self.store.settings.reduced_motion else self.elapsed
                self.swarm.update(self.elapsed)
                self.visitors.update(self.walker,self.part,t)
                for flowers,area in zip(self.groups,self.areas):
                    active = area.bed.start < d + 55 and area.bed.end > d - 5
                    if active != flowers.root.enabled:
                        flowers.root.enabled = active
                    if active:
                        flowers.update(t)
            if args.preview_dir:
                self.preview()
            elif args.snapshot_dir:
                self.snapshot()

        def snapshot(self):
            now = perf_counter()
            if not self.preview_changed:
                self.preview_changed = now
            if now-self.preview_changed < 1.:
                return
            self.preview_changed = now
            if self.preview_stage == 0:
                assert self.walker.distance == self.week.entry(opening_day(args.monday))
                print('Opening day verified',self.hud.day.text,len(self.store.courses),flush=True)
                self.capture('today.png')
                self.show_week()
            elif self.preview_stage == 1:
                self.capture('week.png')
                self.preview_click(self.week_view.day_headers[0])
                assert self.walker.distance == self.week.entry(0)
                self.open_settings()
                self.settings_panel.choose('Cat')
                self.settings_panel.cycle('theme')
                self.settings_panel.cycle('readable')
                self.settings_panel.save()
                self.walker.jump(1.77)
            elif self.preview_stage == 2:
                self.capture('cat.png')
                self.show_week()
                self.week_view.open_agenda()
            else:
                self.capture('agenda.png')
                app.userExit()
            self.preview_stage += 1

        def capture(self, name):
            target = args.preview_dir or args.snapshot_dir
            target.mkdir(parents=True, exist_ok=True)
            filename = Filename.from_os_specific(str((target / name).resolve()))
            if not app.win.saveScreenshot(filename):
                raise RuntimeError(f'Could not save {name}')

        def preview_click(self, target):
            """Verify the visible button wins Ursina's UI hit test before dispatch."""
            from panda3d.core import Point3

            x, y, _ = camera.ui.getRelativePoint(target, Point3(0, 0, 0))
            assert abs(x) < camera.aspect_ratio / 2 and abs(y) < .5
            mouse._pickerNP.reparent_to(scene.ui_camera)
            mouse._pickerRay.set_from_lens(camera._ui_lens_node, 2 * x / camera.aspect_ratio, 2 * y)
            mouse._picker.traverse(camera.ui)
            mouse.find_collision()
            assert mouse.hovered_entity == target, f'Timetable button is obstructed at {x:.2f}, {y:.2f}'
            target.on_click()
            mouse.hovered_entity = None

        def preview_week_size(self, name):
            assert abs(self.week_view.aspect - app.win.getXSize() / app.win.getYSize()) < .01
            course = next(course for course in self.store.for_day(1) if course.code == 'CS 320')
            rendered = ''.join(label.text for label in self.week_view.card_labels[course.id])
            assert ''.join(rendered.split()) == ''.join(course.name.split()), rendered
            self.capture(name)
            print(f'Calendar verified at {app.win.getXSize()}×{app.win.getYSize()}', flush=True)

        def preview(self):
            now = perf_counter()
            if self.preview_start is None:
                self.preview_start = now
            elapsed = now - self.preview_start
            if elapsed > 240:
                raise RuntimeError('Garden walkthrough timed out')
            if self.preview_stage == 0 and 1 < elapsed < 3 and time.dt > 0:
                self.metrics.append(1 / time.dt)
            if self.preview_stage == 0 and elapsed > 3:
                self.capture('monday.png')
                print(f'{self.quality} stationary FPS median {median(self.metrics):.1f} '
                      f'({len(self.metrics)} frames, {app.win.getXSize()}×{app.win.getYSize()})', flush=True)
                # Project a point on the front course volume and use the normal picker.
                from garden.interaction import pick_course_at
                from panda3d.core import Point2
                hit_screen = Point2()
                target = self.path.position(self.beds[0].start + .8, self.beds[0].side * 1.65)
                target.y = .85
                assert camera.lens.project(camera.get_relative_point(scene, target), hit_screen)
                area = pick_course_at(self.picking, hit_screen)
                assert area is not None and area.course.code == 'CS 301', 'Course picking failed'
                self.select(area)
                self.preview_stage = 1
                self.preview_changed = perf_counter()
            elif self.preview_stage == 1 and now - self.preview_changed > .65:
                self.capture('course-details.png')
                self.handle_input('escape')
                assert not self.details.root.enabled
                self.walker.walk(9)
                self.preview_stage = 2
            elif self.preview_stage == 2 and abs(self.walker.distance - 9) < .05:
                self.capture('walking.png')
                original = self.world
                self.walker.jump(self.week.entry(1)-5.9)
                self.preview_world = original
                self.preview_stage = 20
                self.preview_changed = now
            elif self.preview_stage == 20 and now-self.preview_changed>.6:
                self.capture('transition.png')
                self.walker.jump(self.week.entry(1)-.45)
                self.walker.walk(1.)
                self.preview_stage = 21
            elif self.preview_stage == 21 and self.weekday == 1:
                assert self.preview_world is self.world and self.hud.day.text == 'Tuesday'
                self.change_day(-2)
                assert self.weekday == 6 and not self.beds and self.walker.distance == self.week.entry(6)
                self.preview_stage = 3
                self.preview_changed = perf_counter()
            elif self.preview_stage == 3 and now - self.preview_changed > .65:
                self.capture('sunday.png')
                self.change_day(1)
                self.open_social()
                self.preview_stage = 30
                self.preview_changed = now
            elif self.preview_stage == 30 and now-self.preview_changed > .55:
                self.capture('shared-time.png')
                self.preview_click(self.social.slots[0])
                assert not self.visitors.picnic
                self.preview_stage = 31
                self.preview_changed = now
            elif self.preview_stage == 31 and now-self.preview_changed > .55:
                self.capture('invite.png')
                self.preview_click(self.social.switch_button)
                self.preview_click(self.social.accept_button)
                assert self.visitors.picnic and self.book.invite.confirmed
                self.preview_click(self.social.visit)
                self.preview_stage = 32
                self.preview_changed = now
            elif self.preview_stage == 32 and now-self.preview_changed > .65:
                self.capture('picnic.png')
                self.jump(0)
                self.open_editor()
                self.editor.edit(self.store.for_day(0)[0])
                self.preview_stage = 4
                self.preview_changed = perf_counter()
            elif self.preview_stage == 4 and now - self.preview_changed > .65:
                self.capture('course-editor.png')
                self.show_week()
                self.editor.open(6)
                self.exercise_editor()
                if not self.book.invite:
                    self.book.send('You',0,self.book.slots(0)[0])
                if not self.book.invite.confirmed:
                    self.book.accept('Mira')
                self.sync_visitors()
                self.week_view.draw()
                self.open_settings()
                self.preview_stage = 5
                self.preview_changed = perf_counter()
            elif self.preview_stage == 5 and now - self.preview_changed > .65:
                self.capture('settings.png')
                self.settings_panel.toggle_motion()
                self.settings_panel.cycle('sound')
                self.settings_panel.choose('Cat')
                self.settings_panel.save()
                assert Timetable(self.store.path).settings.reduced_motion
                assert self.sound.track.clip and self.sound.track.length > 10
                assert len(self.swarm.buffers[0][1]) < len(self.swarm.phase)/4
                print('Course editor OK: validation, add, overlap, edit, delete, JSON and settings',
                      flush=True)
                self.preview_stage = 6
                self.preview_changed = perf_counter()
            elif self.preview_stage == 6 and now - self.preview_changed > .65:
                self.preview_week_size('weekly-timetable.png')
                monday = self.store.for_day(0)
                self.preview_click(self.week_view.cards[monday[0].id])
                assert self.details.root.enabled and self.details.title.text == 'Algorithms'
                self.preview_stage = 7
                self.preview_changed = perf_counter()
            elif self.preview_stage == 7 and now - self.preview_changed > .65:
                self.capture('weekly-details.png')
                self.handle_input('escape')
                assert self.week_view.root.enabled and not self.details.root.enabled
                self.preview_click(self.week_view.agenda_button)
                self.preview_click(self.week_view.agenda_rows[0])
                assert self.details.root.enabled and self.details.title.text == 'Algorithms'
                self.close_course()
                self.preview_click(self.week_view.back)
                assert not self.week_view.root.enabled and self.world.enabled and self.weekday == 0
                self.show_week()
                self.preview_click(self.week_view.day_headers[2])
                assert self.weekday == 2 and len(self.beds) == len(self.store.for_day(2))
                self.show_week()
                app.win.requestProperties(WindowProperties.size(1040, 720))
                self.preview_stage = 8
                self.preview_changed = perf_counter()
            elif (self.preview_stage == 8 and now - self.preview_changed > .65
                  and app.win.getXSize() == 1040):
                self.preview_week_size('weekly-compact.png')
                app.win.requestProperties(WindowProperties.size(740, 640))
                self.preview_stage = 9
                self.preview_changed = perf_counter()
            elif (self.preview_stage == 9 and now - self.preview_changed > .65
                  and app.win.getXSize() == 740):
                self.preview_week_size('weekly-narrow.png')
                friday = self.store.for_day(4)[0]
                self.preview_click(self.week_view.cards[friday.id])
                assert self.details.root.enabled and self.details.title.text == 'Research Seminar'
                print('Weekly timetable OK: shared data, course/day actions, and 3 viewport widths',
                      flush=True)
                app.userExit()

        def exercise_editor(self):
            editor = self.editor
            editor.fields['end'].text = '08:00'
            editor.submit()
            assert not self.store.for_day(6) and editor.feedback.text
            editor.fields['name'].text = 'Botany Workshop'
            editor.fields['code'].text = 'BIO 101'
            editor.fields['end'].text = '10:00'
            editor.fields['room'].text = 'Greenhouse'
            editor.submit()
            course, = self.store.for_day(6)
            assert course.name == 'Botany Workshop' and len(self.beds) == 1
            assert course.id in self.week_view.cards
            editor.cycle_form_day()
            editor.submit()
            assert editor.save.text == 'Save anyway' and self.store.for_day(6)
            editor.submit()
            assert not self.store.for_day(6) and len(self.store.for_day(0)) == 4
            assert Timetable(self.store.path).for_day(0) == self.store.for_day(0)
            editor.remove()
            editor.remove()
            assert len(self.store.for_day(0)) == 3 and len(self.beds) == 3
            assert course.id not in self.week_view.cards

    if args.preview_dir or args.snapshot_dir:
        with TemporaryDirectory(prefix='garden-preview-') as folder:
            temporary = Path(folder)/'timetable.json'
            if args.snapshot_dir and args.store.exists():
                temporary.write_bytes(args.store.read_bytes())
            Garden(Timetable(temporary))
            app.run()
    else:
        Garden(Timetable(args.store))
        app.run()


if __name__ == '__main__':
    main()
