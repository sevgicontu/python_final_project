"""Procedurally illustrated foliage for the weekly timetable."""

from functools import lru_cache
from math import cos, pi, sin
from random import Random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from ursina import Texture


@lru_cache(maxsize=1)
def night_paper():
    """A finely grained deep-green ground, with light at the perimeter."""
    height, width = 940, 1672
    x, y = np.linspace(0, 1, width)[None, :], np.linspace(0, 1, height)[:, None]
    rng = np.random.default_rng(792)
    moonlight = np.exp(-((x - .11) / .29) ** 2 - ((y - .12) / .55) ** 2)
    lower = np.exp(-((x - .91) / .58) ** 2 - ((y - 1.14) / .60) ** 2)
    wavering = .65 * np.sin(20 * x + 4 * y) * np.cos(11 * y - 3 * x)
    grain = rng.normal(0, .79, (height, width))
    channels = [base + top * moonlight + edge * lower + grain + wavering
                for base, top, edge in zip((8, 21, 22), (2.5, 7, 7), (0, 6, 7))]
    pixels = np.clip(np.stack(channels, axis=-1), 0, 255).astype(np.uint8)
    return Texture(Image.fromarray(pixels), filtering='bilinear')


def _point(draw, x, y, rng, alpha=180, radius=.65, tint=(255, 255, 255)):
    radius *= rng.uniform(.57, 1.42)
    draw.ellipse((x - radius, y - radius, x + radius, y + radius),
                 fill=(*tint, round(alpha * rng.uniform(.49, 1))))


def _blossom(draw, head, radius, rings, rng, tint, lean=.0):
    for ring, (petals, length, width) in enumerate(rings):
        for index in range(petals):
            theta = lean + 2 * pi * (index + ring * .48) / petals
            dx, dy = cos(theta), sin(theta)
            for _ in range(46):
                u = rng.random()
                spread = radius * length * width * rng.uniform(-1, 1) * sin(pi * u) ** .64
                reach = radius * length * (.13 + .87 * u)
                _point(draw, head[0] + reach * dx - spread * dy,
                       head[1] + (reach * dy + spread * dx) * .82, rng,
                       round(108 + 145 * u), .92, tint)
    for _ in range(40):
        angle, r = rng.uniform(0, 2 * pi), radius * .20 * rng.random() ** .5
        _point(draw, head[0] + cos(angle) * r, head[1] + sin(angle) * r, rng, 254, .99, tint)


_SPECIES_RINGS = {
    'cosmos': ((8, 1., .34), (8, .90, .27)),
    'dahlia': ((13, 1., .18), (11, .78, .19), (9, .56, .20), (7, .34, .21)),
    'iris': ((3, 1.16, .35), (3, .72, .37)),
}


def _arc(start, end, bend, t):
    return (start[0] + (end[0] - start[0]) * t + bend * sin(pi * t),
            start[1] + (end[1] - start[1]) * t)


def _sprig(draw, root, tip, radius, species, rng, tint, glow=1.):
    bend = rng.uniform(-.34, .34) * radius
    stem_tint = tuple(round((green + channel) * .5)
                      for green, channel in zip((91, 170, 138), tint))
    for i in range(104):
        t = i / 103
        x, y = _arc(root, tip, bend, t)
        _point(draw, x, y, rng, round(180 * glow), .80, stem_tint)
    for i, t in enumerate((.15, .32, .48, .58)):
        x, y = _arc(root, tip, bend, t)
        reach = radius * rng.uniform(.54, .95) * (-1 if i % 2 else 1)
        for _ in range(80):
            u = rng.random()
            side = rng.uniform(-1, 1) * sin(pi * u) ** .82
            _point(draw, x + u * reach, y - abs(reach) * (.55 * u + .23 * side),
                   rng, round((104 if abs(side) > .12 else 180) * glow), .79, stem_tint)
    if species == 'foxglove':
        for i in range(8):
            t = .57 + .057 * i
            x, y = _arc(root, tip, bend, t)
            sign = -1 if i % 2 else 1
            length = radius * (.72 - .051 * i)
            for _ in range(83):
                u = rng.random()
                flare = (.26 + .43 * u * u) * length
                cross = rng.uniform(-1, 1) * flare
                _point(draw, x + sign * u * length, y + .58 * u * length + cross * .61, rng,
                       round((123 + 126 * u) * glow), .92, tint)
    else:
        rings = _SPECIES_RINGS.get(species, _SPECIES_RINGS['cosmos'])
        _blossom(draw, tip, radius, rings, rng, tint, rng.random() * pi)


@lru_cache(maxsize=32)
def flower_stamp(species, rgb):
    """Render bright petals over a soft halo tinted with the course colour."""
    species = species.lower()
    rng = Random(species)
    image = Image.new('RGBA', (200, 220))
    draw = ImageDraw.Draw(image)
    petals = tuple(round(channel * .70 + 255 * .30) for channel in rgb)
    for root, tip, radius in (((103, 207), (50, 107), 29),
                              ((103, 205), (153, 93), 32),
                              ((100, 210), (104, 52), 41)):
        _sprig(draw, root, tip, radius, species, rng, petals)

    # Thicken points just enough to retain their highlights at small card sizes.
    alpha = image.getchannel('A')
    spread = alpha.filter(ImageFilter.MaxFilter(3))
    halo = Image.new('RGBA', image.size, rgb)
    halo.putalpha(spread.filter(ImageFilter.GaussianBlur(6)).point(lambda a: round(a * .70)))
    body = Image.new('RGBA', image.size, petals)
    body.putalpha(ImageChops.subtract(spread, alpha).point(lambda a: round(a * .52)))
    return Texture(Image.alpha_composite(Image.alpha_composite(halo, body), image),
                   filtering='mipmap')


def _leaf(draw, start, angle, size, chroma, rng):
    """Draw a curved two-tone leaf around a thin, highlighted vein."""
    x, y = start
    dx, dy = cos(angle), sin(angle)
    shape = [[], [], []]
    for i in range(19):
        t = i / 18
        lobe = size * .24 * sin(pi * t) ** .85
        curl = size * .13 * sin(pi * t)
        spine = (x + dx * size * t - dy * curl, y + dy * size * t + dx * curl)
        for layer, offset in zip(shape, (lobe, -.78 * lobe, 0)):
            layer.append((spine[0] - dy * offset, spine[1] + dx * offset))
    lit = tuple(round(value * rng.uniform(.82, 1.15)) for value in chroma)
    shadow = tuple(round(value * .57) for value in lit)
    ridge = tuple(round(value * 1.2) for value in lit)
    draw.polygon(shape[0] + shape[2][::-1], fill=(*lit, 236))
    draw.polygon(shape[1] + shape[2][::-1], fill=(*shadow, 228))
    draw.line(shape[2][:15], fill=(*ridge, 225), width=1)


def _canopy(draw, start, end, rng, bend=24, spread=67, count=17):
    positions = [_arc(start, end, bend, i / 36) for i in range(37)]
    for i, (a, b) in enumerate(zip(positions, positions[1:])):
        width = max(1, round((1 - i / 39) * spread / 4))
        draw.line((a, b), fill=(24, 37, 34, 249), width=width)
        draw.line(((a[0] + 1, a[1] - 1), (b[0] + 1, b[1] - 1)),
                  fill=(48, 58, 46, 186), width=max(1, width // 5))
    for i in range(count):
        t = .08 + .90 * (i / count)
        x, y = _arc(start, end, bend, t)
        angle = (-1 if i % 2 else 1) * rng.uniform(.45, 2.1)
        if end[0] < start[0]:
            angle += pi
        length = spread * rng.uniform(.42, 1.09) * (1 - .34 * t)
        tint = (rng.randrange(32, 54), rng.randrange(77, 107), rng.randrange(67, 101))
        _leaf(draw, (x, y), angle, length, tint, rng)


@lru_cache(maxsize=1)
def tableau_frame():
    """Transparent perimeter branches, moon and flowering border."""
    size = (1672, 940)
    rng = Random(467)
    y, x = np.ogrid[:size[1], :size[0]]
    distance = np.hypot(y - 69, x - 157)
    core = np.clip(20.4 - distance, 0, 1)
    halo = .33 * np.exp(-(distance / 29) ** 2) + .105 * np.exp(-(distance / 69) ** 2)
    alpha = np.clip(core * .995 + halo, 0, 1)
    mottles = np.sin(x * .28 + np.sin(y * .38)) * np.cos(y * .21 - x * .18)
    rgb = np.stack([np.clip(component + 7 * mottles * core, 0, 255)
                    for component in (236, 242, 207)], axis=-1)
    pixels = np.dstack((rgb, 255 * alpha)).astype(np.uint8)
    image = Image.fromarray(pixels)
    draw = ImageDraw.Draw(image)
    for _ in range(29):
        _point(draw, rng.uniform(47, 1570), rng.uniform(8, 128), rng, 102, .92, (182, 208, 227))
    _canopy(draw, (-20, 163), (93, 4), rng, 18, 87, 19)
    _canopy(draw, (11, 12), (321, 8), rng, -16, 65, 24)
    _canopy(draw, (-19, 70), (235, 126), rng, 13, 53, 16)
    _canopy(draw, (-24, 946), (223, 923), rng, -12, 78, 14)
    _canopy(draw, (1, 965), (36, 793), rng, -19, 86, 17)
    _canopy(draw, (1686, 962), (1445, 918), rng, 32, 78, 15)
    _canopy(draw, (1686, 946), (1635, 754), rng, 23, 64, 13)
    for root, tip, radius, species, tint in (
        ((57, 928), (80, 855), 12, 'cosmos', (203, 170, 237)),
        ((34, 919), (26, 844), 8, 'iris', (244, 222, 137)),
        ((1660, 937), (1558, 875), 12, 'cosmos', (200, 153, 227)),
        ((1660, 932), (1599, 854), 8, 'dahlia', (235, 201, 129)),
        ((1149, 136), (1066, 58), 15, 'iris', (215, 173, 242)),
        ((1154, 139), (1037, 80), 11, 'cosmos', (189, 141, 194)),
        ((1152, 139), (1095, 65), 8, 'dahlia', (245, 210, 129)),
        ((1619, 852), (1513, 695), 22, 'iris', (86, 112, 138)),
        ((1608, 857), (1405, 755), 17, 'cosmos', (87, 107, 135)),
        ((1548, 857), (1481, 775), 13, 'iris', (98, 107, 146)),
        ((1621, 841), (1595, 609), 25, 'cosmos', (100, 116, 151)),
        ((1612, 849), (1569, 717), 19, 'foxglove', (105, 120, 153)),
    ):
        _sprig(draw, root, tip, radius, species, rng, tint, glow=.8)
    return Texture(image, filtering='bilinear')
