"""A generated, softly looped nocturnal soundscape."""
from pathlib import Path
import wave
import numpy as np


def compose(path):
    rate = 22050
    t = np.arange(16*rate)/rate
    rng = np.random.default_rng(173)
    wind = np.convolve(rng.normal(size=len(t)),np.ones(62)/62,mode='same')
    audio = wind*(.47+.14*np.sin(.79*t))
    for a in [1.5,2.,5.4,8.6,9.,12.7]:
        local = t-a
        audio += .036*np.sin(6.283*local*(2650+75*local))*np.exp(-110*local**2)
    for a,f in [(1,659),(6,493.88),(10,587.33)]:
        u = np.maximum(t-a,0.)
        audio += .036*np.sin(2*np.pi*f*u)*np.minimum(1,u*13)*np.exp(-1.34*u)
    audio *= np.clip(np.minimum(t,16-t)*2,0,1)
    with wave.open(str(path),'wb') as out:
        out.setparams((1,2,rate,len(t),'NONE',''))
        out.writeframes((audio*30000).astype('<i2').tobytes())


class Soundscape:
    def __init__(self):
        self.track = None

    def set(self, volume):
        if volume == 'Off' and self.track is None:
            return
        if self.track is None:
            from ursina import Audio
            self.track = Audio(Path(__file__).resolve().parents[1]/'assets/woodland.wav', loop=True, autoplay=False, volume=0)
            self.track.play()
        self.track.volume = {'Off':0,'Low':.22,'Medium':.48,'High':.85}[volume]
