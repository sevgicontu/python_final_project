from pathlib import Path
import wave

from panda3d.core import DynamicTextFont, Filename, TextNode

ASSETS = Path(__file__).resolve().parents[1] / 'assets'


def test_portable_fonts():
    node = TextNode('coverage')
    for name in ['lato','lora','ibmplexmono']:
        base = ASSETS/'fonts'/name
        assert 'OPEN FONT LICENSE' in base.with_suffix('.txt').read_text(encoding='utf8').upper()
        face = DynamicTextFont(Filename.from_os_specific(str(base.with_suffix('.ttf'))))
        assert face.isValid()
        node.setFont(face)
        assert all(node.hasCharacter(char) for char in 'ÇçĞğIİıiÖöŞşÜü‹›×…–0123456789')


def test_soundscape_has_audio():
    with wave.open(str(ASSETS/'woodland.wav'),'rb') as clip:
        assert clip.getnframes()/clip.getframerate()==16
        assert any(clip.readframes(clip.getnframes()))
