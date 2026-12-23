from dataclasses import replace
import json
import pytest
from core.picnic import Picnic
from core.storage import Timetable, Settings


@pytest.mark.parametrize('sender,receiver',[('You','Mira'),('Mira','You')])
def test_consent_and_restart(tmp_path,sender,receiver):
    store = Timetable(tmp_path/'test.json')
    p = Picnic(store)
    assert p.invite is None
    assert 600 not in p.slots(0) and 630 in p.slots(0)
    for start in [600, 480, 640]:
        with pytest.raises(ValueError):
            p.send(sender,0,start)
    p.send(sender,0,630)
    assert not Picnic(store).invite.confirmed
    for actor in [sender, 'Other']:
        with pytest.raises(ValueError):
            p.accept(actor)
    with pytest.raises(ValueError):
        p.send(receiver,0,630)
    p.accept(receiver)
    assert Picnic(store).invite.confirmed
    p.cancel(sender)
    assert Picnic(store).invite is None


def test_rejection_and_conflicts(tmp_path):
    s = Timetable(tmp_path/'test.json')
    p = Picnic(s)
    p.send('You',0,630)
    p.cancel('Mira')
    assert not p.invite
    p.send('You',0,630)
    p.accept('Mira')
    s.save_course(replace(s.courses[0],id=None,start=659,end=685))
    p.reconcile()
    assert not p.invite and not Picnic(s).invite


def test_old_file_and_backup(tmp_path):
    path = tmp_path/'user.json'
    s = Timetable(path)
    data = json.loads(path.read_text(encoding='utf8'))
    data.update(version=1,settings={'quality':'Medium','reduced_motion':True})
    data['courses'][0]['notes'] = 'İğde çiçeği'
    path.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
    before = path.read_bytes()
    old = Timetable(path)
    assert old.settings == Settings('Medium',True)
    assert path.read_bytes()==before
    cfg = Settings('High',False,'Jade','Radiant','Low','Cat',True)
    old.save_settings(cfg)
    new = Timetable(path)
    assert new.settings==cfg and new.courses==old.courses
    assert new.courses[0].notes == 'İğde çiçeği'
    new.save_settings(Settings())
    assert (tmp_path/'user.json.v1.bak').read_bytes()==before
    for bad in [dict(theme='Missing'),dict(sound=True),dict(readable=1),dict(companion='Firefly')]:
        with pytest.raises(ValueError):
            new.save_settings(replace(cfg,**bad))
    assert Timetable(path).settings == Settings()
