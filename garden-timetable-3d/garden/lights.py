"""Batched lanterns, small wild flowers and a drifting firefly swarm."""
from math import sin, cos, tau
from random import Random
import numpy as np
from panda3d.core import Vec3, OmniBoundingVolume, Geom

from garden.environment import Geometry, pergola, branch, leaves, radial
from garden.particles import make_points, _attach_points

PALETTE = [(251,194,122),(132,214,238),(213,162,250),(139,238,182),
           (255,151,178),(239,222,139),(160,184,255)]


def entrances(parent, path, week):
    for part, tint in zip(week.sections, PALETTE):
        s = part.start + .3
        rng = Random(119 + part.day)
        g = Geometry()
        pergola(g,path,s,rng)
        # The arch is visible on approach. A plaque identifies the next section.
        from ui.hud import DAYS, text
        from ursina import Entity, color
        plaque = Entity(parent=parent, model='cube',scale=(1.46,.30,.075),
                        position=path.position(s-.861,-1.54)+Vec3(0,1.93,0),
                        rotation_y=path.heading(s),color=color.rgb32(43,37,42))
        name = text(parent,DAYS[part.day],size=8.1,tint=color.rgb32(*tint),align=0,serif=True)
        name.rotation_y = plaque.rotation_y
        branch(g,path.position(s-.81,-1.49)+Vec3(0,1.76,0),
               path.position(s-.54,-1.45)+Vec3(0,1.76,0),.044,.046,(100,80,53),5)
        name.position = path.position(s-.916,-1.54)+Vec3(0,1.93,0)
        points = []
        for i in range(23):
            x = (i-11)*.119
            p = path.position(s-.81, x) + Vec3(0, 2.59+.16*x*x, 0)
            if i:
                branch(g, prev, p, .011,.011,(132,98,66),4)
            prev = p
            if not i%2:
                points.append([*p, *(np.array(tint)/255), 1.])
        for side in [-1,1]:
            p = path.position(s-.55, side*1.44)
            for i in range(20):
                q = p + radial(i*.69,.173,.26+.101*i)
                points.append([*q, *(np.array(tint)/255), .85])
            for i in range(29):
                q = path.position(s+rng.uniform(-1.,.9), side*rng.uniform(1.55,3.15))
                leaves(g,rng,q,rng.uniform(.25,.62),7,(42,93,76))
            for j in range(12):
                d = part.start+1.14+j*.18
                q = path.position(d,side*rng.uniform(1.28,1.7))
                leaves(g,rng,q,.39,7,(62,113,78))
                points.append([*(q+Vec3(0,rng.uniform(.17,.39),0)),*(np.array(tint)/255),.82])
        g.attach(parent,'arbor')
        # Anchor LOD measurements on each gate, not the origin of the week.
        anchor = parent.attachNewNode('lanterns')
        origin = path.position(s)
        anchor.setPos(origin)
        pts = np.array(points)
        pts[:,:3] -= tuple(origin)
        make_points(anchor,'fairy lights',[pts],9,True)
        pts[:,6] *= .32
        make_points(anchor,'glow',[pts],36,True)
        if not part.beds:
            meadow(parent,path,part,rng,tint)


def meadow(parent,path,part,rng,tint):
    g = Geometry()
    points = []
    for i in range(210):
        s = part.start + rng.uniform(3.9,part.length-5)
        base = path.position(s,(-1)**i*rng.uniform(1.1,3.75))
        p = base + Vec3(.08,.22+rng.random()*.32,.04)
        branch(g,base,p,.011,.005,(45,111,72),3)
        leaves(g,rng,base,.31,5,(58,109,78))
        hue = rng.choice([tint,(104,180,189),(202,185,229)])
        for j in range(5):
            q = p + radial(j*tau/5,.042,.026)
            a = g.vertex(p,(179,138,67))
            b = g.vertex(q+radial(j*tau/5+1.57,.023),hue)
            c = g.vertex(q-radial(j*tau/5+1.57,.023),hue)
            g.indices.extend((a,b,c))
        points.append([*p,1.,.9,.58,.81])
    g.attach(parent,'wood anemones')
    node = parent.attachNewNode('meadow')
    origin = path.position(part.start)
    node.setPos(origin)
    pts = np.array(points)
    pts[:,:3] -= tuple(origin)
    make_points(node,'pollen',[pts],5,True)


class Fireflies:
    """Two dynamic point arrays for the bright cores and a translucent halo."""
    def __init__(self, parent, path):
        self.path = path
        self.root = parent.attachNewNode('fireflies')
        self.buffers = []
        rng = np.random.default_rng(465)
        self.phase = rng.uniform(0, tau, int(path.length * 4))
        self.home = np.array([tuple(path.position(s, rng.choice([-1,1])*rng.uniform(.56,4)))
                              for s in rng.uniform(0,path.length,len(self.phase))])
        self.home[:,1] = rng.uniform(.3,2.37,len(self.phase))
        self.reduced = None

    def configure(self, reduced):
        if self.reduced == reduced:
            return
        self.reduced = reduced
        self.buffers.clear()
        self.root.getChildren().detach()
        self.sl = slice(None,None,5 if reduced else 1)
        n = len(self.phase[self.sl])
        for size,k in [(26,.29),(6,1.)]:
            node = _attach_points(self.root,'swarm',np.ones((n,7)),size,True)
            node.node().setBounds(OmniBoundingVolume())
            node.node().setFinal(True)
            buf = np.empty(n,dtype=[('pos','<f4',3), ('rgba','u1',4)])
            buf['rgba'][:,:3] = (255,243,148)
            self.buffers.append((node,buf,k))

    def update(self, t):
        p = self.phase[self.sl]
        t *= .16 if self.reduced else 1.
        xyz = self.home[self.sl] + np.column_stack((.28*np.cos(t*.59+p),
              .2*np.sin(t*.82+2*p),.3*np.sin(t*.49+p))) * (.27 if self.reduced else 1.)
        for node,buf,k in self.buffers:
            buf['pos'] = xyz
            buf['rgba'][:,3] = k*(148+100*np.sin(1.35*t+p))
            data = node.node().modifyGeom(0).modifyVertexData()
            data.modifyArray(0).modifyHandle().setData(buf.tobytes())
