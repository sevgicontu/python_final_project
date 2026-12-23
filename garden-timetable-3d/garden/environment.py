"""Static, batched midnight garden geometry. All distances are in world metres."""
from math import cos, sin, tau
from random import Random

import numpy as np
from panda3d.core import (Geom, GeomNode, GeomTriangles, GeomVertexData,
                          GeomVertexFormat, Vec3)


def tone(c, k):
    return c[0]*k, c[1]*k, c[2]*k


def radial(a, radius, h=0):
    return Vec3(radius*cos(a), h, radius*sin(a))


class Geometry:
    def __init__(self):
        self.vertices = []
        self.indices = []

    def vertex(self, p, c):
        self.vertices.append((p.x, p.y, p.z, *c))
        return len(self.vertices)-1

    def strip(self, a, b):
        for i in range(1, len(a)):
            self.indices.extend((a[i-1], b[i-1], b[i], b[i], a[i], a[i-1]))

    def attach(self, parent, name):
        v = np.asarray(self.vertices, dtype=np.float32)
        data = GeomVertexData(name, GeomVertexFormat.getV3c4(), Geom.UHStatic)
        data.setNumRows(len(v))
        buf = np.empty(len(v), dtype=[('pos','<f4',3), ('rgba','u1',4)])
        buf['pos'] = v[:, :3]
        buf['rgba'][:, :3] = np.clip(v[:, 3:], 0, 255)
        buf['rgba'][:, 3] = 255
        data.modifyArray(0).modifyHandle().setData(buf.tobytes())
        tris = GeomTriangles(Geom.UHStatic)
        tris.setIndexType(Geom.NTUint32)
        tris.modifyVertices().modifyHandle().setData(np.asarray(self.indices, '<u4').tobytes())
        geom = Geom(data)
        geom.addPrimitive(tris)
        node = GeomNode(name)
        node.addGeom(geom)
        model = parent.attachNewNode(node)
        model.setTwoSided(True)
        model.setLightOff(1)
        return model


def stone(g, rng, p, yaw, width, depth, tint, chips):
    """Roughly squared flagstone with a chipped bevel and mineral flecks."""
    x = radial(-yaw, width)
    z = radial(tau/4-yaw, depth)
    center = g.vertex(p, tone(tint, 1.16))
    top, rim, base = [], [], []
    for i in range(13):
        a = (i+rng.uniform(-.22,.22))*tau/13
        v = (x*cos(a)+z*sin(a)) * (rng.uniform(.89,1)/max(abs(cos(a)),abs(sin(a)))**.65)
        top.append(g.vertex(p+v*.94, tone(tint,rng.uniform(.64,1.12))))
        rim.append(g.vertex(p+v-Vec3(0,.022,0), tone(tint,rng.uniform(.41,.85))))
        base.append(g.vertex(p+v-Vec3(0,.14,0), (13,19,24)))
    for i in range(len(top)):
        g.indices.extend((center,top[i-1],top[i]))
    g.strip(top+top[:1],rim+rim[:1])
    g.strip(rim+rim[:1],base+base[:1])
    for _ in range(chips):
        q = p+x*rng.uniform(-.73,.73)+z*rng.uniform(-.66,.66)+Vec3(0,.001,0)
        c = tone(tint,rng.uniform(.52,1.52))
        g.indices.extend([g.vertex(q,c),g.vertex(q+x*rng.uniform(.01,.06),c),
                          g.vertex(q+z*.024,c)])


def leaves(g, rng, root, scale, count, tint):
    """Lance-shaped leaves folded along a brighter central vein."""
    for i in range(count):
        angle = i*2.4+rng.random()*.6
        span = scale*rng.uniform(.55,1.17)
        out = radial(angle,span*rng.uniform(.44,.94))
        side = radial(angle+tau/4,span*rng.uniform(.07,.21))
        rise = Vec3(0,span*rng.uniform(.34,1),0)
        hue = tone(tint, rng.uniform(.54,1.31))
        mid = root+out*.45+rise*.77
        b = g.vertex(root,tone(hue,.21))
        l = g.vertex(mid-side,tone(hue,.72))
        m = g.vertex(mid+rise*.12,tone(hue,1.18))
        r = g.vertex(mid+side,tone(hue,.5))
        t = g.vertex(root+out+rise*rng.uniform(.5,1.2),hue)
        g.indices.extend((b,l,m,b,m,r,l,m,t,m,r,t))


def branch(g, a, b, radius, tip, tint, sides=7):
    axis = (b-a).normalized()
    u = axis.cross(Vec3(0,0,1) if abs(axis.z)<.9 else Vec3(1,0,0)).normalized()
    v = axis.cross(u)
    start, end = [], []
    for i in range(sides):
        t = i*tau/sides
        n = u*cos(t)+v*sin(t)
        h = .78+.33*n.y-.25*n.x+.14*cos(3*t)
        start.append(g.vertex(a+n*radius, tone(tint,h*.8)))
        end.append(g.vertex(b+n*tip, tone(tint,h)))
    g.strip(start+start[:1],end+end[:1])


def ground(g, path, rng, detail):
    previous = []
    for s in np.arange(-7,path.length+16,.32):
        row = []
        for d in np.arange(-13,13.01,.32):
            p = path.position(s,d)
            p.y = -.065 + rng.uniform(-.024,.024)+max(0,abs(d)-3.45)*(.26+.13*sin(s+d))
            k = rng.uniform(.55,1.34)*(.85+.21*cos(3*s+d))
            row.append(g.vertex(p,tone((17,43,37), k)))
        g.strip(previous,row)
        previous = row
    s = -4
    while s < path.length+5:
        depth = rng.uniform(.32,.51)
        s += depth
        p = path.position(s,.115*sin(4*s))
        p.y = rng.uniform(.004,.022)
        tint = rng.choice([(92,97,109),(103,101,105),(88,96,106),(97,101,114)])
        stone(g,rng,p,path.heading(s)*tau/360+rng.uniform(-.11,.11),
              rng.uniform(.63,.86),depth,tint,int(67*detail))
        s += depth+.048


def undergrowth(g, path, rng, detail):
    for side in (-1,1):
        for _ in range(int((path.length+8)*detail*47)):
            s = rng.uniform(-4,path.length+4)
            distance = rng.uniform(.7,5.6)
            if side == 1 and .85 < distance < 2.55 and any(abs(s-a)<.95 for a in path.clearings):
                continue
            p = path.position(s,distance*side)
            p.y = -.07+max(0,distance-3.45)*.22
            if distance < .96:
                scale = rng.uniform(.07,.17)
            elif distance < 3.55:
                scale = rng.uniform(.11,.29) if distance<1.48 else rng.uniform(.23,.51)
            else:
                scale = rng.uniform(.38,1.16)
            hue = rng.choice([(34,84,68),(24,72,70),(49,85,56),(28,59,62)])
            leaves(g,rng,p,scale,7,tone(hue,.81+.22*sin(s*2+distance)))
        for _ in range(int((path.length+7)*detail*12)):
            s = rng.uniform(-3,path.length+4)
            p = path.position(s,side*rng.uniform(.56,1.27))
            p.y = -.054
            leaves(g,rng,p,rng.uniform(.08,.19),6,rng.choice([(65,97,57),(39,75,57)]))


def forest(g, path, rng, detail):
    bark = (27,31,38)
    for side in (-1,1):
        for i in range(int((path.length+15)*1.25)):
            s = rng.uniform(-6,path.length+9)
            d = rng.uniform(4.35,12)
            p = path.position(s, d*side)
            if s > path.length+5:
                p.x *= .54
            r = rng.uniform(.11,.54)
            trunk = p+Vec3(rng.uniform(-.52,.52),rng.uniform(2.3,4.3),0)
            crown = trunk+Vec3(rng.uniform(-1,1),rng.uniform(4,9),0)
            branch(g,p-Vec3(0,.3,0),trunk,r*1.4,r*.77,bark)
            branch(g,trunk,crown,r*.82,r*.31,bark)
            if d>7.6:
                continue
            for _ in range(4):
                twig = trunk+Vec3(-side*rng.uniform(.7,2.6),rng.uniform(.4,2.8),rng.uniform(-2,2))
                branch(g,trunk,twig,r*.51,.04,bark)
                for _ in range(int(detail*4)):
                    q = twig+radial(rng.random()*tau,rng.random()*.84,rng.uniform(-.35,.42))
                    leaves(g,rng,q,rng.uniform(.5,1.4),9,(16,41,42))
                if rng.random()<.42:
                    length = rng.uniform(.45,1.7)
                    branch(g,twig,twig-Vec3(0,length,0),.014,.007,(25,51,42),3)
                    for j in range(int(length*7)):
                        leaves(g,rng,twig-Vec3(0,j/7,0),.17,3,(31,63,50))


def pergola(g, path, s, rng):
    wood = (61,51,49)
    def at(x, y, z):
        return path.position(s+z,x)+Vec3(0,y,0)
    for x in (-1.44,1.44):
        for z in (-.52,.52):
            branch(g,at(x,-.12,z),at(x,2.94,z),.124,.111,wood,4)
            branch(g,at(x,2.08,z),at(x*.55,2.86,z),.066,.066,wood,4)
            for y in (.23,.3,2.21,2.27):
                branch(g,at(x,y,z),at(x,y+.035,z),.133,.133,(151,109,64),4)
            for j in range(29):
                p = at(x,j*.1,z)+radial(j*.56,.118)
                leaves(g,rng,p,rng.uniform(.11,.32),6,(45,84,60))
        branch(g,at(x,3,-.96),at(x,3,.96),.12,.12,wood,4)
    for z in (-.76,-.38,0,.38,.76):
        branch(g,at(-1.9,2.91,z),at(1.9,2.91,z),.105,.105,wood,4)
        for _ in range(29):
            x = rng.uniform(-1.98,1.98)
            leaves(g,rng,at(x,2.95,z),rng.uniform(.21,.63),9,(41,77,54))
            for j in range(rng.randint(0,6)):
                leaves(g,rng,at(x,2.91-j*.092,z),.19,4,(32,69,49))


def build_environment(parent, path, quality):
    """Attach three static draw batches to the scene's world root."""
    detail = {'Low':.42,'Medium':.7,'High':1.}.get(quality,.7)
    for i, builder in enumerate((ground, undergrowth, forest)):
        g = Geometry()
        builder(g,path,Random(841+i),detail)
        g.attach(parent,builder.__name__)
