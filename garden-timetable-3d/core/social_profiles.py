"""Local username directory and friend requests, stored in JSON (not authentication)."""
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile


def read_json(path):
    with path.open(encoding='utf-8') as source:
        return json.load(source)


def write_json(path, payload):
    """Replace a file only after a complete write, as in timetable storage."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                prefix=f'.{path.name}.', delete=False) as stream:
            temp = Path(stream.name)
            json.dump(payload, stream, indent=2, ensure_ascii=False)
            stream.write('\n')
        temp.replace(path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


class Profiles:
    def __init__(self, path):
        self.path = Path(path)
        self.users_path = self.path / 'users.json'
        self.friends_path = self.path / 'friends.json'
        if not self.users_path.exists():
            write_json(self.users_path, {'users': ['You', 'Mira'], 'active': 'You'})
        if not self.friends_path.exists():
            write_json(self.friends_path, [{'first': 'Mira', 'second': 'You',
                                           'sender': 'You', 'accepted': True}])

    def _users(self):
        return read_json(self.users_path)

    def _rows(self):
        return read_json(self.friends_path)

    def resolve(self, username):
        target = username.strip().casefold()
        for name in self._users()['users']:
            if name.casefold() == target:
                return name
        raise ValueError('Username not found on this device.')

    @property
    def active(self):
        return self._users()['active']

    def switch(self, username):
        username = self.resolve(username)
        users = self._users()
        users['active'] = username
        write_json(self.users_path, users)
        return username

    def register(self, username):
        username = username.strip()
        if not re.fullmatch(r'[A-Za-z0-9_]{3,20}', username):
            raise ValueError('Use 3–20 letters, numbers or underscores.')
        users = self._users()
        if any(name.casefold() == username.casefold() for name in users['users']):
            raise ValueError('Username already exists.')
        users['users'].append(username)
        users['active'] = username
        write_json(self.users_path, users)
        return username

    def _pair(self, actor, other):
        actor, other = self.resolve(actor), self.resolve(other)
        if actor == other:
            raise ValueError('You cannot invite yourself.')
        return actor, other, tuple(sorted((actor, other), key=str.casefold))

    @staticmethod
    def _find(rows, pair):
        return next((row for row in rows if (row['first'], row['second']) == pair), None)

    def request(self, actor, other):
        actor, other, pair = self._pair(actor, other)
        rows = self._rows()
        if self._find(rows, pair) is not None:
            raise ValueError('Already friends or request pending.')
        rows.append({'first': pair[0], 'second': pair[1], 'sender': actor, 'accepted': False})
        write_json(self.friends_path, rows)

    def accept(self, actor, other):
        actor, other, pair = self._pair(actor, other)
        rows = self._rows()
        row = self._find(rows, pair)
        if row is None or row['sender'] != other or row['accepted']:
            raise ValueError('Only the recipient can accept a pending request.')
        row['accepted'] = True
        write_json(self.friends_path, rows)

    def dismiss(self, actor, other):
        actor, other, pair = self._pair(actor, other)
        rows = self._rows()
        row = self._find(rows, pair)
        if row is None or row['accepted']:
            raise ValueError('No pending request.')
        rows.remove(row)
        write_json(self.friends_path, rows)

    def connections(self, actor):
        actor = self.resolve(actor)
        result = []
        for row in self._rows():
            first, second = row['first'], row['second']
            if actor in (first, second):
                name = second if actor == first else first
                status = 'friend' if row['accepted'] else 'sent' if row['sender'] == actor else 'received'
                result.append((name, status))
        return sorted(result, key=lambda r: (r[1] != 'received', r[0].casefold()))

    def friends(self, actor):
        return [name for name, status in self.connections(actor) if status == 'friend']
