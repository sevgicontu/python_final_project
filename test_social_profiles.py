import json
import pytest
from core.picnic import Picnic
from core.storage import Timetable


def test_profiles_requests_and_persistence(tmp_path):
    store = Timetable(tmp_path/'test.json')
    book = Picnic(store)
    p = book.profiles
    p.register('ezgi')
    p.register('sevgi')
    assert p.active == 'sevgi'
    with pytest.raises(ValueError):
        p.register('EZGI')
    with pytest.raises(ValueError):
        p.request('ezgi','EZGI')
    with pytest.raises(ValueError):
        p.request('ezgi','unknown')
    p.request('ezgi','SEVGI')
    assert p.connections('ezgi') == [('sevgi','sent')]
    assert p.connections('sevgi') == [('ezgi','received')]
    with pytest.raises(ValueError):
        p.accept('ezgi','sevgi')
    with pytest.raises(ValueError):
        p.request('sevgi','ezgi')
    with pytest.raises(ValueError):
        book.send('ezgi',0,630,'sevgi')
    p.accept('sevgi','ezgi')
    p.switch('EZGI')
    assert Picnic(store).profiles.active == 'ezgi'
    assert Picnic(store).profiles.friends('sevgi') == ['ezgi']
    book.send('ezgi',0,630,'sevgi')
    with pytest.raises(ValueError):
        book.accept('Mira')
    with pytest.raises(ValueError):
        book.cancel('You')
    book.accept('sevgi')
    p.switch('Mira')
    assert book.visible_invite is None
    p.switch('sevgi')
    assert book.visible_invite.confirmed
    assert Picnic(store).invite.confirmed
    assert Picnic(store).invite.recipient == 'sevgi'
    book.cancel('sevgi')
    assert not book.invite


def test_decline_and_json_files(tmp_path):
    store = Timetable(tmp_path/'test.json')
    book = Picnic(store)
    p = book.profiles
    p.register('new_user')
    p.request('new_user','You')
    p.dismiss('You','new_user')
    assert p.connections('new_user') == []
    p.request('new_user','You')
    p.dismiss('new_user','You')
    assert Picnic(store).profiles.connections('new_user') == []
    assert json.loads(p.users_path.read_text())['active'] == 'new_user'
    assert len(json.loads(p.friends_path.read_text())) == 1
    assert json.loads(book.path.read_text()) is None
    assert {f.name for f in p.path.iterdir()} == {'users.json','friends.json','invitations.json'}


def test_invalid_actions_do_not_modify_json(tmp_path):
    store = Timetable(tmp_path/'test.json')
    book = Picnic(store)
    p = book.profiles
    before = {f: f.read_bytes() for f in p.path.iterdir()}
    with pytest.raises(ValueError):
        p.register('bad name')
    with pytest.raises(ValueError):
        p.request('You','Mira')
    with pytest.raises(ValueError):
        book.send('You',0,600,'Mira')
    assert all(f.read_bytes() == data for f,data in before.items())
