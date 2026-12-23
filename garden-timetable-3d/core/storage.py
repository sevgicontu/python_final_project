"""File-backed timetable and settings for a single desktop user."""

from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from core.models import Course, validate_course
from core.sample import SAMPLE_COURSES

QUALITIES = ('High', 'Medium', 'Low')
SPECIES = ('foxglove', 'cosmos', 'dahlia', 'iris')


@dataclass(frozen=True)
class Settings:
    quality: str = 'High'
    reduced_motion: bool = False
    theme: str = 'Moonlight'
    petals: str = 'Bright'
    sound: str = 'Off'
    companion: str = 'Butterfly'
    readable: bool = False

    def validate(self):
        for key, values in OPTIONS.items():
            value = getattr(self, key)
            if type(value) is not type(values[0]) or value not in values:
                raise ValueError('Invalid setting ' + key)


OPTIONS = dict(quality=QUALITIES, theme=('Moonlight', 'Twilight', 'Jade'),
               petals=('Bright', 'Soft', 'Radiant'), sound=('Off', 'Low', 'Medium', 'High'),
               companion=('Butterfly', 'Cat', 'Rabbit', 'None'),
               reduced_motion=(False, True), readable=(False, True))


class Timetable:
    def __init__(self, path: Path):
        self.path = path
        if not path.exists():
            self.courses = [replace(course, id=i) for i, course in enumerate(SAMPLE_COURSES, 1)]
            self.settings = Settings()
            self._save(self.courses, self.settings)
            return
        with path.open(encoding='utf-8') as source:
            records = json.load(source)
        if records['version'] not in (1, 2):
            raise ValueError('Unsupported timetable file version')
        self.settings = Settings(**records['settings'])
        self.courses = [Course(**(row | {'color': tuple(row['color'])})) for row in records['courses']]
        for course in self.courses:
            validate_course(course)
        self.settings.validate()

    def for_day(self, weekday: int):
        if type(weekday) is not int or not 0 <= weekday <= 6:
            raise ValueError('weekday must be an integer from 0 to 6')
        return sorted((course for course in self.courses if course.weekday == weekday),
                      key=lambda course: (course.start, course.end, course.code, course.id))

    def overlaps(self, course: Course):
        """Find other lessons occurring in the same open time interval."""
        return [other for other in self.for_day(course.weekday)
                if other.id != course.id and other.start < course.end and other.end > course.start]

    def save_course(self, course: Course):
        validate_course(course)
        if course.species not in SPECIES:
            raise ValueError('Choose a flower species')
        if course.id is None:
            course = replace(course, id=1 + max((row.id for row in self.courses), default=0))
        elif all(row.id != course.id for row in self.courses):
            raise ValueError('This course no longer exists')
        # Courses with a shared code also share a visual identity.
        related = [replace(row, color=course.color, species=course.species)
                   if row.code.casefold() == course.code.casefold() else row
                   for row in self.courses if row.id != course.id]
        self._save([*related, course], self.settings)
        return course

    def delete_course(self, course_id: int):
        self._save([row for row in self.courses if row.id != course_id], self.settings)

    def save_settings(self, settings: Settings):
        settings.validate()
        self._save(self.courses, settings)

    def _save(self, courses, settings):
        """Replace the JSON only after a complete write."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {'version': 2, 'settings': asdict(settings),
                   'courses': [asdict(course) for course in courses]}
        # Keep the original document byte-for-byte before the first extended save.
        backup = self.path.with_name(self.path.name + '.v1.bak')
        if self.path.exists() and not backup.exists():
            original = self.path.read_bytes()
            if json.loads(original)['version'] == 1:
                with backup.open('xb') as out:
                    out.write(original)
        temp_path = None
        try:
            with NamedTemporaryFile(mode='w', encoding='utf-8', dir=self.path.parent,
                                    prefix=f'.{self.path.name}.', delete=False) as stream:
                temp_path = Path(stream.name)
                json.dump(payload, stream, indent=2, ensure_ascii=False)
                stream.write('\n')
            temp_path.replace(self.path)
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
        self.courses, self.settings = courses, settings
