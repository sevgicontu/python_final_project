"""Procedural night sky texture on a camera-centered celestial dome."""

from math import cos, sin, pi
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
import numpy as np
from ursina import Entity, Mesh, Texture


def build_sky():
    """Create a textured inward-facing dome with a moon and distant stars."""
    width, height = 2048, 1024
    v, u = np.ogrid[0:height, 0:width]
    horizon = np.exp(-((v - 517) / 109) ** 2)
    dx = u - 1007
    dy = (v - 475) * 1.04
    distance = np.hypot(dx, dy)
    rng = np.random.default_rng(621)
    noise = rng.normal(0, .45, (height, width))
    haze = np.exp(-distance / 75)
    halo = np.exp(-distance / 15)
    moon = np.clip((7.4 - distance) * 1.6, 0, 1)
    sky = np.empty((height, width, 3), dtype=np.uint8)
    for index, (base, green, light) in enumerate(zip((7, 12, 17), (7, 21, 21), (229, 241, 221))):
        channel = base + green * horizon + haze * (14 + index * 3) + 60 * halo + noise
        moon_surface = light + 5 * np.sin(dx * .51 + dy * .31) * np.cos(dy * .42)
        sky[:, :, index] = np.clip(channel * (1 - moon) + moon_surface * moon, 0, 255)
    for x, y, brightness in zip(rng.integers(0, width, 1100), rng.integers(70, 500, 1100),
                                rng.integers(22, 120, 1100)):
        if distance[y, x] > 20:
            sky[y, x] = np.minimum(255, sky[y, x].astype(int) + brightness)
    with TemporaryDirectory() as folder:
        texture_path = Path(folder) / 'night.png'
        Image.fromarray(sky).save(texture_path)
        texture = Texture(texture_path, filtering="bilinear")

    vertices, uvs, faces = [], [], []
    rings, slices = 20, 56
    for ring in range(rings + 1):
        latitude = pi * (ring / rings - .5)
        for column in range(slices + 1):
            angle = 2 * pi * (column / slices - .5)
            vertices.append((sin(angle) * cos(latitude), sin(latitude),
                             cos(angle) * cos(latitude)))
            uvs.append((column / slices, ring / rings))
    for ring in range(rings):
        for column in range(slices):
            first = ring * (slices + 1) + column
            below = first + slices + 1
            faces.extend(((first, below, first + 1), (first + 1, below, below + 1)))
    dome = Entity(model=Mesh(vertices=vertices, uvs=uvs, triangles=faces),
                  texture=texture, scale=78, double_sided=True)
    dome.setFogOff(1)
    dome.setDepthWrite(False)
    dome.setBin('background', 0)
    return dome
