"""Local role-play only. No credentials or private friend timetable."""
from dataclasses import asdict, dataclass, replace
from core.social_profiles import Profiles, read_json, write_json

# Sample availability used for all local demo profiles.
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
    recipient: str | None = None

    @property
    def confirmed(self):
        return self.recipient is not None and self.accepted_by == self.recipient


class Picnic:
    """One current local invitation, persisted in JSON."""
    def __init__(self, store):
        self.store = store
        directory = store.path.with_name(store.path.name + '.social')
        self.profiles = Profiles(directory)
        self.path = directory / 'invitations.json'
        if not self.path.exists():
            write_json(self.path, None)
        self.reconcile()

    def slots(self, day):
        busy = self.store.for_day(day)
        return [t for a, b in SHARED[day] for t in range(a, b-DURATION+1, DURATION)
                if not any(c.start < t + DURATION and c.end > t for c in busy)]

    def _save(self, invite):
        write_json(self.path, asdict(invite) if invite is not None else None)
        self.invite = invite

    def reconcile(self):
        row = read_json(self.path)
        self.invite = Invite(**row) if row is not None else None
        if self.invite and self.invite.start not in self.slots(self.invite.day):
            self._save(None)

    @property
    def visible_invite(self):
        inv = self.invite
        return inv if inv and self.profiles.active in (inv.sender, inv.recipient) else None

    def send(self, actor, day, start, recipient=None):
        actor = self.profiles.resolve(actor)
        if recipient is None and actor in PEOPLE:
            recipient = PEOPLE[1-PEOPLE.index(actor)]
        if recipient is None:
            raise ValueError('Select a friend first')
        recipient = self.profiles.resolve(recipient)
        if recipient not in self.profiles.friends(actor):
            raise ValueError('Only accepted friends can be invited')
        if start not in self.slots(day):
            raise ValueError('Choose a shared free slot')
        self.reconcile()
        if self.invite is not None:
            raise ValueError('An invitation already exists')
        self._save(Invite(day, start, actor, recipient=recipient))

    def accept(self, actor):
        actor = self.profiles.resolve(actor)
        self.reconcile()
        current = self.invite
        if (not current or current.recipient != actor or current.confirmed or
                current.start not in self.slots(current.day)):
            raise ValueError('Only the recipient can accept a free slot')
        self._save(replace(current, accepted_by=actor))

    def cancel(self, actor):
        actor = self.profiles.resolve(actor)
        self.reconcile()
        if self.invite is None or actor not in (self.invite.sender, self.invite.recipient):
            raise ValueError('Only participants can cancel an invitation')
        self._save(None)
