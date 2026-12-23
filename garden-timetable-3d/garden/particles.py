"""Batched, soft-edged point sprites for the garden's botanical detail."""

from functools import lru_cache

import numpy as np
from panda3d.core import (
    Geom, GeomNode, GeomPoints, GeomVertexData,
    GeomVertexFormat, LODNode, PNMImage, TexGenAttrib, Texture,
    TextureStage, TransparencyAttrib,
)


@lru_cache(maxsize=1)
def _sprite():
    size = 32
    image = PNMImage(size, size, 4)
    for y in range(size):
        for x in range(size):
            distance = ((2 * (x + .5) / size - 1) ** 2
                        + (2 * (y + .5) / size - 1) ** 2)
            alpha = max(0., 1. - distance) ** 1.7
            image.setXelA(x, y, 1., 1., 1., alpha)
    texture = Texture("botanical particle")
    texture.load(image)
    texture.setMinfilter(Texture.FTLinear)
    texture.setMagfilter(Texture.FTLinear)
    return texture


def make_points(parent, name, batches, size, luminous=False):
    """Attach one draw batch of XYZ positions and linear RGBA tints."""
    if not batches:
        return None
    vertices = np.concatenate(batches).astype(np.float32, copy=False)
    lod = parent.attachNewNode(LODNode(name + ' detail'))
    lod.node().addSwitch(16, 0)
    lod.node().addSwitch(135, 16)
    _attach_points(lod, name, vertices, size, luminous)
    _attach_points(lod, name + ' distant', vertices[::2], size * 1.12, luminous)
    return lod


def _attach_points(parent, name, vertices, size, luminous):
    data = GeomVertexData(name, GeomVertexFormat.getV3c4(), Geom.UHStatic)
    data.setNumRows(len(vertices))
    # The standard format packs float XYZ and normalized eight-bit RGBA.
    layout = np.dtype([("xyz", "<f4", 3), ("rgba", "u1", 4)])
    buffer = np.empty(len(vertices), dtype=layout)
    buffer["xyz"] = vertices[:, :3]
    buffer["rgba"] = (255 * np.clip(vertices[:, 3:], 0, 1)).astype(np.uint8)
    data.modifyArray(0).modifyHandle().setData(buffer.tobytes())

    primitive = GeomPoints(Geom.UHStatic)
    primitive.addNextVertices(len(vertices))
    primitive.closePrimitive()
    geom = Geom(data)
    geom.addPrimitive(primitive)
    node = GeomNode(name)
    node.addGeom(geom)
    points = parent.attachNewNode(node)
    points.setRenderModeThickness(size)
    points.setTexture(_sprite(), 1)
    points.setTexGen(TextureStage.getDefault(), TexGenAttrib.MPointSprite)
    points.setLightOff(1)
    points.setTransparency(TransparencyAttrib.MAlpha)
    points.setDepthWrite(False)
    points.setBin("transparent", 9 if luminous else 5)
    return points
