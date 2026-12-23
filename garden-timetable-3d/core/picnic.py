"""Local role-play only. No credentials or private friend timetable."""
from contextlib import closing
from dataclasses import dataclass
import sqlite3

# Only these intervals are shared by the fictional second profile.
SHARED = (((600, 750), (960, 1080)), ((600, 840),), ((540, 900),),
          ((660, 780),), ((600, 870),), ((720, 930),), ((840, 990),))
PEOPLE = ('You', 'Mira')
DURATION = 30


@dataclass(frozen=True)
class Invite:
    day: int
    start: int
    sender: str
    accepted_by: str | None = None

    @property
    def confirmed(self):
        return {self.sender, self.accepted_by} == set(PEOPLE)


class Picnic:
    """One current invitation. Sending records the sender's consent."""
    def __init__(self, store):
        self.store = store
        self.path = store.path.with_name(store.path.name + '.picnic.sqlite3')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS invitation (
                id INTEGER PRIMARY KEY CHECK(id=1), day INTEGER, start INTEGER,
                sender TEXT NOT NULL, accepted_by TEXT,
                CHECK(accepted_by IS NULL OR accepted_by <> sender))""")
        self.reconcile()

    def slots(self, day):
        busy = self.store.for_day(day)
        return [t for a, b in SHARED[day] for t in range(a, b-DURATION+1, DURATION)
                if not any(c.start < t + DURATION and c.end > t for c in busy)]

    def reconcile(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            row = db.execute('SELECT day,start,sender,accepted_by FROM invitation').fetchone()
            self.invite = Invite(*row) if row else None
            if self.invite and self.invite.start not in self.slots(self.invite.day):
                db.execute('DELETE FROM invitation')
                self.invite = None

    def send(self, actor, day, start):
        if actor not in PEOPLE or start not in self.slots(day):
            raise ValueError('Choose a shared free slot')
        with closing(sqlite3.connect(self.path)) as db, db:
            if not db.execute('INSERT OR IGNORE INTO invitation VALUES(1,?,?,?,NULL)',
                              (day, start, actor)).rowcount:
                raise ValueError('An invitation already exists')
        self.reconcile()

    def accept(self, actor):
        current = self.invite
        if (not current or actor not in PEOPLE or current.sender == actor or
                current.confirmed or current.start not in self.slots(current.day)):
            raise ValueError('Only the recipient can accept a free slot')
        with closing(sqlite3.connect(self.path)) as db, db:
            if not db.execute("""UPDATE invitation SET accepted_by=?
                WHERE sender=? AND day=? AND start=? AND accepted_by IS NULL""",
                (actor, current.sender, current.day, current.start)).rowcount:
                raise ValueError('Invitation changed')
        self.reconcile()

    def cancel(self, actor):
        if actor not in PEOPLE:
            raise ValueError('Unknown user')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('DELETE FROM invitation')
        self.reconcile()
