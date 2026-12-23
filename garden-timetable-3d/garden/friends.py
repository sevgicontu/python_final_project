"""Original flocked miniatures. Portraits and garden visitors instance the same meshes."""
from functools import lru_cache
from math import sin, cos, tau, pi
from random import Random
from panda3d.core import NodePath, Vec3
from ursina import Entity
from garden.environment import Geometry, branch, tone

CREAM = (255,227,189)
PEACH = (249,147,142)
GOLD = (251,188,83)
COCOA = (53,31,46)
IVORY = (255,250,229)
SAGE = (104,201,170)
ROSE = (232,126,151)


class Plush(Geometry):
    def __init__(self):
        super().__init__()
        self.rng = Random(983)

    def oval(self, center, radii, hue, tilt=0, fur=False, taper=0, pleats=0):
        """Parametric surface with directional shading, sheen and fine nap."""
        steps = 36 if fur or pleats else 14
        rings = steps//2
        previous = []
        for j in range(rings+1):
            v = pi*(j/rings-.5)
            row = []
            for i in range(steps+1):
                a = i*tau/steps
                x,y,z = cos(v)*cos(a), sin(v), cos(v)*sin(a)
                h = 1-taper*y+pleats*cos(14*a)
                nx,ny = x*cos(tilt)-y*sin(tilt), x*sin(tilt)+y*cos(tilt)
                nap = self.rng.uniform(-.006,.006) if fur else 0
                dx,dy,dz = x*(radii[0]*h+nap), y*(radii[1]+nap), z*(radii[2]*h+nap)
                p = Vec3(*center)+Vec3(dx*cos(tilt)-dy*sin(tilt),dx*sin(tilt)+dy*cos(tilt),dz)
                light = .69 + .25*ny - .14*nx - .19*z
                rim = max(0,1-abs(z))**3
                tint = tuple(k*(light+self.rng.uniform(-.055,.055)) + rim*c
                             for k,c in zip(hue,(36,36,49) if fur else (12,10,18)))
                row.append(self.vertex(p,tint))
                if fur and i%2 == 0:
                    for _ in range(2):
                        base = p+Vec3(*(self.rng.uniform(-.009,.009) for _ in range(3)))
                        tip = base+Vec3(nx,ny,z)*self.rng.uniform(.007,.018)
                        self.indices.extend((self.vertex(base,tint),
                            self.vertex(base+Vec3(.004,.003,0),tint),self.vertex(tip,tone(tint,1.09))))
            self.strip(previous,row)
            previous = row

    def flower(self,x,y,z):
        for i in range(5):
            a = i*tau/5
            self.oval((x+.038*cos(a),y+.038*sin(a),z),(.032,.032,.021),IVORY)
        self.oval((x,y,z-.024),(.026,.026,.018),GOLD)

    def mammal(self, cat):
        fur = (237,163,102) if cat else CREAM
        coat = SAGE if cat else ROSE
        for side in [-1,1]:
            if cat:
                self.oval((side*.218,.902,.006),(.134,.194,.088),fur,-side*.39,True,.48)
                self.oval((side*.233,.952,-.061),(.067,.105,.031),PEACH,-side*.39,False,.38)
            else:
                self.oval((side*.159,1.051,0),(.109,.296,.094),fur,-side*.18,True)
                self.oval((side*.16,1.073,-.074),(.068,.225,.028),PEACH,-side*.18)
            self.oval((side*.145,.088,-.105),(.118,.088,.151),fur,fur=True)
            self.oval((side*.145,.077,-.235),(.062,.046,.022),PEACH)
        self.oval((0,.303,0),(.245,.241,.193),coat,0,True,.23,.048)
        for i in range(28):
            a = i*tau/28
            self.oval((.226*cos(a),.154,.184*sin(a)),(.036,.027,.029),IVORY)
        for side in [-1,1]:
            self.oval((side*.203,.365,-.063),(.089,.141,.095),coat,side*.54,True)
            self.oval((side*.229,.285,-.149),(.073,.092,.079),fur,side*.41,True)
            self.oval((side*.077,.444,-.164),(.107,.06,.039),IVORY,side*.41)
        for y in [.247,.319,.392]:
            self.oval((0,y,-.201),(.021,.021,.013),GOLD)
        for i in range(10):
            a = i*tau/10
            self.oval((.246*cos(a),.226,.201*sin(a)),(.016,.016,.015),IVORY)
        self.oval((0,.714,0),(.365,.29,.299),fur,0,True,.11)
        if cat:
            for i in [-1,0,1]:
                self.oval((i*.071,.904,-.198),(.021,.058,.022),(155,83,58),i*.22)
        for side in [-1,1]:
            self.oval((side*.192,.632,-.242),(.066,.039,.018),PEACH)
            self.oval((side*.124,.721,-.283),(.044,.049,.032),(39,24,37))
            self.oval((side*.124-.012,.739,-.313),(.012,.014,.007),IVORY)
            self.oval((side*.124+.012,.702,-.313),(.006,.006,.005),(245,194,146))
            self.oval((side*.038,.633,-.293),(.062,.051,.028),IVORY)
            branch(self,Vec3(0,.63,-.325),Vec3(side*.026,.615,-.323),.005,.003,COCOA)
        self.oval((0,.66,-.326),(.027,.017,.016),COCOA if cat else (150,79,80))
        self.flower(.242,.91,-.168)
        if cat:
            self.oval((.301,.193,.086),(.149,.073,.067),fur,.24,True)
            self.oval((.43,.264,.09),(.07,.113,.071),CREAM,-.28,True)

    def butterfly(self):
        for side in [-1,1]:
            for i,(x,y,w,h) in enumerate([(.227,.68,.254,.358),(.21,.352,.199,.22)]):
                tilt = -side*.72 if not i else side*.55
                for k,col in enumerate([(87,58,127),(173,134,233) if not i else (240,143,180), (247,197,151)]):
                    self.oval((side*x,y,-k*.025),(w*(1-k*.25),h*(1-k*.25),.056),col,tilt,True)
                for j in range(5):
                    a = (j-2)*.38
                    self.oval((side*(x+w*.83*cos(a)),y+h*.74*sin(a),-.062),
                              (.021,.021,.01),IVORY)
            branch(self,Vec3(0,.654,0),Vec3(.132*side,.947,0),.014,.007,COCOA)
            self.oval((.132*side,.947,0),(.031,.031,.031),GOLD)
        self.oval((0,.432,-.068),(.084,.222,.089),GOLD,fur=True)
        self.oval((0,.666,-.098),(.136,.134,.11),CREAM,fur=True)
        for side in [-1,1]:
            self.oval((side*.051,.673,-.203),(.019,.023,.014),COCOA)
            self.oval((side*.051-.005,.68,-.215),(.006,.006,.005),IVORY)
        self.flower(0,.538,-.171)

    def picnic(self):
        for i in range(14):
            for j in range(12):
                c = [(168,71,88),(236,144,127),(255,222,177)][i%2+j%2]
                ids = [self.vertex(Vec3((i+a-7)*.104,.025,(j+b-6)*.105),c)
                       for a,b in [(0,0),(1,0),(1,1),(0,1)]]
                self.indices.extend([*ids[:3],ids[0],ids[2],ids[3]])
        self.oval((.472,.143,-.127),(.173,.14,.145),(185,115,61),taper=-.22)
        for i in range(16):
            a,b = i*pi/16,(i+1)*pi/16
            branch(self,Vec3(.472+.148*cos(a),.212+.201*sin(a),-.127),
                   Vec3(.472+.148*cos(b),.212+.201*sin(b),-.127),.013,.013,GOLD)
        for i in range(3):
            self.oval((.388+i*.076,.264,-.132),(.05,.052,.052),[ROSE,GOLD,SAGE][i])
        self.oval((-.344,.043,-.276),(.15,.02,.142),IVORY)
        self.oval((-.344,.089,-.276),(.102,.055,.1),GOLD)
        self.oval((-.344,.14,-.276),(.091,.023,.091),IVORY)
        self.oval((-.344,.176,-.276),(.036,.038,.036),ROSE)


@lru_cache(maxsize=5)
def model(kind):
    g = Plush()
    if kind == 'Butterfly':
        g.butterfly()
    else:
        g.mammal(kind == 'Cat')
        if kind == 'Picnic':
            g.picnic()
    return g.attach(NodePath('studio'),kind)


def miniature(parent,kind):
    root = Entity(parent=parent)
    model(kind).copyTo(root)
    return root


def portrait(parent,kind,x,y,height):
    root = miniature(parent,kind)
    root.scale = height / {'Rabbit':1.36,'Cat':1.12,'Butterfly':.92}[kind]
    root.position = (x,y-height*.5,-.088)
    root.rotation_y = -12
    root.rotation_x = -6
    return root


class Visitors:
    def __init__(self,parent,path):
        self.path = path
        self.root = Entity(parent=parent)
        self.friend = None
        self.picnic = None

    def configure(self,kind,week,invite):
        from ursina import destroy
        if self.friend:
            destroy(self.friend)
        if self.picnic:
            destroy(self.picnic)
        self.kind = kind
        self.friend = miniature(self.root,kind) if kind != 'None' else None
        self.picnic = None
        if invite and invite.confirmed:
            s = week.sections[invite.day].picnic
            self.picnic = miniature(self.root,'Picnic')
            self.picnic.position = self.path.position(s,1.66)
            self.picnic.rotation_y = self.path.heading(s)+22
            self.picnic.scale = .93

    def update(self,walker,part,t):
        if self.picnic:
            self.picnic.scale_y = .93+.006*sin(2*t)
        if not self.friend:
            return
        d = walker.distance
        if self.kind == 'Butterfly':
            s = d+3.45+.31*cos(.74*t)
            offset = .85+.32*sin(.65*t)
            self.friend.position = self.path.position(s,offset)+Vec3(0,1.32+.18*sin(1.4*t),0)
            self.friend.rotation_y = self.path.heading(s)+21*sin(t)
            self.friend.rotation_z = 13*sin(t*.9)
            self.friend.scale = (.17+.068*sin(6*t),.21,.21)
        else:
            # A resting companion at a fixed spot, never sliding with the camera.
            s = part.start+5.2
            self.friend.position = self.path.position(s,.92)+Vec3(0,.035,0)
            self.friend.rotation_y = self.path.heading(s)+14+5*sin(t*.63)
            self.friend.scale = (.57,.57+.008*sin(t*2),.57)
            self.friend.rotation_z = (3 if self.kind=='Cat' else 1.2)*sin(.8*t)
