"""Bloom: a procedural, walkable visualization of a daily course timetable.

Uses only the Python standard library and Tkinter. No image assets needed.
"""
import hashlib
import math
import random
import tkinter as tk
from bisect import bisect_left
from datetime import datetime
from tkinter import ttk, messagebox

from course import Course
from analytics import DAYS, find_free_slots, time_to_minutes

BG = '#0b0a0d'
INK = '#f0e9db'
MUTED = '#99949d'
PALETTE = ('#d88aa8', '#e8b85d', '#8c83dc', '#83b39b',
           '#8ca8d9', '#db906f', '#b3c56b', '#c5a0d1')


def stable_seed(value):
    return int.from_bytes(hashlib.sha256(value.encode('utf-8')).digest()[:8], 'big')


def course_color(course):
    return PALETTE[stable_seed(course.code.casefold()) % len(PALETTE)]


def mix(a, b, t):
    return tuple(round(x + (y-x)*t) for x, y in zip(a, b))


def rgb(color):
    return tuple(int(color[i:i+2], 16) for i in (1, 3, 5))


def duration_label(minutes):
    return f'{minutes//60}h {minutes%60:02d}m'


class Path:
    """Arc-length parameterized, smooth, normalized garden path."""
    def __init__(self, width, height):
        self.points = []
        self.lengths = [0.0]
        # A winding promenade; it begins at the lower left and ends upper right.
        for i in range(401):
            t = i / 400
            x = width * (.07 + .86*t)
            y = height * (.76 - .48*t + .18*math.sin(3.4*math.pi*t))
            self.points.append((x, y))
            if i:
                self.lengths.append(self.lengths[-1] + math.dist(self.points[-2], self.points[-1]))
        self.total = self.lengths[-1]

    def point(self, fraction):
        target = max(0, min(1, fraction)) * self.total
        i = bisect_left(self.lengths, target)
        if i == 0:
            return self.points[0]
        a, b = self.points[i-1], self.points[i]
        u = (target-self.lengths[i-1])/(self.lengths[i]-self.lengths[i-1])
        return (a[0]+u*(b[0]-a[0]), a[1]+u*(b[1]-a[1]))

    def nearest(self, x, y):
        i = min(range(len(self.points)), key=lambda j: math.dist(self.points[j], (x, y)))
        return self.lengths[i]/self.total, math.dist(self.points[i], (x, y))


def course_positions(courses):
    """Preserve chronological order; longer breaks create longer walks.

    A baseline separation makes adjacent classes individually selectable.
    """
    if not courses:
        return []
    if len(courses) == 1:
        return [.50]
    weights = [35 + max(0, time_to_minutes(b.start_time)-time_to_minutes(a.end_time))
               for a, b in zip(courses, courses[1:])]
    # Compress exceptionally long breaks so they cannot hide adjacent stops.
    weights = [math.sqrt(w) for w in weights]
    cumulative = [0.0]
    for weight in weights:
        cumulative.append(cumulative[-1]+weight)
    return [.16 + .68*v/cumulative[-1] for v in cumulative]


class Dots:
    """Tiny opaque pixels, not blurred sprites. Composited into a single PPM."""
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.background = rgb(BG)
        self.data = bytearray(bytes(self.background) * (width*height))

    def dot(self, x, y, color, size=1):
        x, y = int(x), int(y)
        color = bytes(color)
        for dy in range(size):
            if 0 <= y+dy < self.h:
                for dx in range(size):
                    if 0 <= x+dx < self.w:
                        p = ((y+dy)*self.w+x+dx)*3
                        self.data[p:p+3] = color

    def oval(self, rng, x, y, rx, ry, count, color, angle=0, intensity=1):
        ca, sa = math.cos(angle), math.sin(angle)
        for _ in range(count):
            a = rng.uniform(0, math.tau)
            r = math.sqrt(rng.random())
            u, v = rx*r*math.cos(a), ry*r*math.sin(a)
            tone = mix(self.background, color, min(1, intensity*rng.uniform(.45, 1)))
            self.dot(x+u*ca-v*sa, y+u*sa+v*ca, tone, rng.choices((1,2,3), (5,5,1))[0])

    def stem(self, rng, x, y, top_x, top_y, scale, intensity=1):
        green = rgb('#6d9474')
        count = max(10, int(math.dist((x,y),(top_x,top_y))*2))
        for i in range(count):
            t = i/max(1,count-1)
            px = x+(top_x-x)*t + math.sin(t*math.pi)*scale*5
            py = y+(top_y-y)*t
            self.dot(px+rng.uniform(-1,1), py, mix(self.background, green, intensity*rng.uniform(.5,1)), 1)
        for side, t in ((-1,.34),(1,.60)):
            px = x+(top_x-x)*t
            py = y+(top_y-y)*t
            self.oval(rng, px+side*8*scale, py-3*scale, 12*scale, 3.4*scale,
                      max(12,int(60*scale)), green, angle=-side*.45, intensity=intensity)

    def flower(self, rng, x, y, scale, color, intensity=1, style=0):
        # Five to eight dotted petals, a pollen center and a curved green stem.
        tx = x + rng.uniform(-8,8)*scale
        ty = y - 31*scale
        self.stem(rng, x, y, tx, ty, scale, intensity)
        petals = 5 + style%4
        for k in range(petals):
            a = k*math.tau/petals + .25
            radius = 8.5*scale
            tint = mix(color, (246,230,225), rng.uniform(.12,.55))
            self.oval(rng, tx+radius*math.cos(a), ty+radius*math.sin(a)*.8,
                      8.5*scale, 4.7*scale, max(15,int(95*scale*scale)), tint,
                      angle=a, intensity=intensity)
        self.oval(rng, tx, ty, 4.2*scale, 3.5*scale, max(10,int(48*scale)),
                  (240,193,103), intensity=intensity)

    def image(self, master):
        header = f'P6\n{self.w} {self.h}\n255\n'.encode('ascii')
        return tk.PhotoImage(master=master, data=header+bytes(self.data), format='PPM')


class GardenView(tk.Toplevel):
    def __init__(self, master, planner, on_close=None):
        super().__init__(master)
        self.planner = planner
        self.on_close = on_close
        self.title('Bloom — A Garden of Time')
        self.geometry('1220x760')
        self.minsize(760, 540)
        self.configure(bg=BG)
        self.protocol('WM_DELETE_WINDOW', self.close)
        self.day = DAYS[datetime.now().weekday()]
        self.progress = 0.0
        self.target = None
        self.walk_job = None
        self.resize_job = None
        self.path = None
        self.stops = []
        self.selected = None
        self.day_buttons = {}

        header = tk.Frame(self, bg=BG)
        header.pack(fill='x', padx=30, pady=(19,8))
        tk.Label(header, text='bloom.', font=('Georgia', 30, 'italic'), bg=BG, fg=INK).pack(side='left')
        tk.Label(header, text='A  G A R D E N  O F  T I M E', font=('Consolas',9), bg=BG, fg=MUTED).pack(side='left', padx=20)
        self.button(header, 'Classic view ↗', self.close).pack(side='right')
        self.button(header, '+ Add course', self.add_course, accent=True).pack(side='right', padx=10)
        nav = tk.Frame(self, bg=BG)
        nav.pack(fill='x', padx=30, pady=(4,0))
        for day in DAYS:
            b = self.button(nav, day[:3], lambda d=day: self.change_day(d))
            b.pack(side='left', padx=(0,8))
            self.day_buttons[day] = b
        self.summary = tk.Label(self, bg=BG, fg=MUTED, font=('Consolas', 10))
        self.summary.pack(anchor='w', padx=30, pady=(8, 0))
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0, takefocus=True)
        self.canvas.pack(fill='both', expand=True, padx=20, pady=6)
        footer = tk.Frame(self, bg=BG)
        footer.pack(fill='x', padx=30, pady=(0,14))
        tk.Label(footer, text='← →  Walk     ·     Click path to move     ·     Hover over a flower     ·     Enter to inspect',
                 bg=BG, fg=MUTED, font=('Consolas', 9), anchor='w').pack(side='left')
        self.status = tk.Label(footer, text='', bg=BG, fg=INK, font=('Consolas',9))
        self.status.pack(side='right')
        self.canvas.bind('<Configure>', self.on_resize)
        self.canvas.bind('<Motion>', self.on_hover)
        self.canvas.bind('<Leave>', self.on_leave)
        self.canvas.bind('<Button-1>', self.on_click)
        self.bind('<Left>', lambda e: self.step(-1))
        self.bind('<Down>', lambda e: self.step(-1))
        self.bind('<Right>', lambda e: self.step(1))
        self.bind('<Up>', lambda e: self.step(1))
        self.bind('<Return>', self.inspect_nearest)
        self.bind('<Escape>', lambda e: self.clear_detail())
        self.update_nav()
        self.canvas.focus_set()

    def button(self, parent, text, command, accent=False):
        return tk.Button(parent, text=text, command=command, relief='flat', borderwidth=0,
                         font=('Segoe UI', 10), padx=12, pady=6, cursor='hand2',
                         bg='#d6dba9' if accent else '#201e24', fg=BG if accent else INK,
                         activebackground='#bfc99a', activeforeground=BG)

    def update_nav(self):
        for day, button in self.day_buttons.items():
            button.configure(bg='#d6dba9' if day == self.day else '#201e24',
                             fg=BG if day == self.day else INK)

    def change_day(self, day):
        self.stop_walk()
        if self.resize_job is not None:
            self.after_cancel(self.resize_job)
            self.resize_job = None
        self.day = day
        self.progress = 0
        self.selected = None
        self.update_nav()
        self.draw()
        self.canvas.focus_set()

    def on_resize(self, _event):
        if self.resize_job is not None:
            self.after_cancel(self.resize_job)
        self.resize_job = self.after(100, self.draw)

    def draw(self):
        self.resize_job = None
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        if w < 10 or h < 10:
            return
        self.canvas.delete('all')
        self.canvas.configure(cursor='')
        self.selected = None
        self.path = Path(w, h)
        courses = sorted((c for c in self.planner.courses if c.day == self.day), key=lambda c:c.start_time)
        fractions = course_positions(courses)
        rng = random.Random(stable_seed(self.day))
        art = Dots(w,h)
        scale = max(.55, min(1.4, min(w/1000,h/500)))
        # Low-key pointillist wildflower patches. They are not course hotspots.
        for _ in range(145):
            x, y = rng.uniform(12,w-12), rng.uniform(35,h-12)
            _, distance = self.path.nearest(x,y)
            if distance < 35*scale or (x < w*.27 and y < h*.19):
                continue
            color = rgb(rng.choice(('#434c3b','#7d8260','#665875','#6d6658','#425365')))
            art.oval(rng,x,y,rng.uniform(12,45)*scale,rng.uniform(4,15)*scale,
                     120,color,intensity=.82)
            if rng.random() < .35:
                art.flower(rng,x,y,rng.uniform(.25,.50)*scale,color,.87)
        # Low banks of tiny wildflowers give the path a botanical edge. The
        # large, saturated flowers remain the only selectable course markers.
        for j in range(44):
            t = .07 + .87*j/43
            px, py = self.path.point(t)
            if any(abs(t-f)<.065 for f in fractions):
                continue
            for side in (-1,1):
                x = px + rng.uniform(-12,12)*scale
                y = py + side*rng.uniform(32,56)*scale
                if not (24<x<w-24 and 32<y<h-20):
                    continue
                shade = rgb(rng.choice(('#82709a','#718a68','#b09075','#a17b91','#5d7591')))
                art.oval(rng,x,y,22*scale,7*scale,110,shade,intensity=.65)
                for k in range(2):
                    art.flower(rng,x+rng.uniform(-12,12)*scale,y,
                               rng.uniform(.22,.35)*scale,shade,.8,k)
        # The path is made of individual stippled stones, with black space between.
        number = max(24, int(self.path.total/(15*scale)))
        for i in range(number+1):
            x,y = self.path.point(i/number)
            color = rgb(rng.choice(('#bba79d','#d2baaa','#8b827b','#b0a0ad','#c5b3a2')))
            art.oval(rng,x,y,10.5*scale,5.7*scale,int(150*scale),color,angle=rng.uniform(-.4,.4), intensity=.9)
        self.stops = []
        flower_scale = scale * min(1.3, 5/max(3,len(courses)))
        for i,(course,fraction) in enumerate(zip(courses,fractions)):
            x,y = self.path.point(fraction)
            side = -1 if i%2==0 else 1
            fy = max(65*flower_scale,min(h-42*flower_scale,y+side*52*flower_scale))
            color = rgb(course_color(course))
            local = random.Random(stable_seed(f'{course.code}|{course.day}|{course.start_time}'))
            # A small bed of foliage and one distinctive, prominent flower.
            art.oval(local,x,fy+18*flower_scale,26*flower_scale,8*flower_scale,
                     int(180*flower_scale),rgb('#57725b'),intensity=.85)
            for j in range(4):
                ox = (-1 if j%2==0 else 1)*(18+j*3)*flower_scale
                art.flower(local,x+ox,fy+local.uniform(6,15)*flower_scale,
                           local.uniform(.35,.55)*flower_scale,color,.67,j)
            art.flower(local,x,fy+10*flower_scale,1.22*flower_scale,color,1,i)
            center_y = fy-28*flower_scale
            self.stops.append((course,fraction,x,center_y, max(24,32*flower_scale)))
        self.photo = art.image(self.canvas)
        self.canvas.create_image(0,0,anchor='nw',image=self.photo)
        self.canvas.create_rectangle(10, 5, 245, 99, fill=BG, outline='')
        self.canvas.create_text(20,12,anchor='nw',text=self.day,font=('Georgia',34,'italic'),fill=INK)
        self.canvas.create_text(22,76,anchor='nw',text='DAILY WALK  /  '+f'{len(courses):02d} SESSIONS',font=('Consolas',10),fill=MUTED)
        px,py = self.path.point(.055)
        label = self.canvas.create_text(px,py,text=self.day.upper(),font=('Consolas',10,'bold'),fill=INK)
        x1,y1,x2,y2 = self.canvas.bbox(label)
        backing = self.canvas.create_rectangle(x1-5,y1-3,x2+5,y2+3,fill=BG,outline='#71675f')
        self.canvas.tag_lower(backing,label)
        if not courses:
            self.canvas.create_text(w*.51,h*.34,text='A day to breathe.',font=('Georgia',26,'italic'),fill=INK)
            self.canvas.create_text(w*.51,h*.34+36,text='No courses scheduled. Your path is open.',font=('Segoe UI',11),fill=MUTED)
        total = sum(time_to_minutes(c.end_time)-time_to_minutes(c.start_time) for c in courses)
        free = sum(time_to_minutes(b)-time_to_minutes(a) for a,b in find_free_slots(self.planner.courses,self.day))
        self.summary.configure(text=f'{len(courses)} sessions   /   {duration_label(total)} class   /   {duration_label(free)} free (08–18)')
        self.draw_character()

    def draw_character(self):
        self.canvas.delete('walker')
        if self.path is None:
            return
        x,y = self.path.point(self.progress)
        # 9x11 pixel sprite, drawn on top of the scenery, not baked into it.
        sprite = ('...ooo...', '..ooooo..', '..oo.oo..', '...ooo...', '..ooooo..',
                  '.o.ooo.o.', '...ooo...', '...ooo...', '..oo.oo..', '..oo.oo..', '.oo...oo.')
        unit = 2
        self.canvas.create_oval(x-8,y-3,x+8,y+3,fill='#37343e',outline='',tags='walker')
        for row,line in enumerate(sprite):
            for col,pixel in enumerate(line):
                if pixel=='o':
                    x1=x+(col-4.5)*unit; y1=y+(row-11)*unit
                    self.canvas.create_rectangle(x1,y1,x1+unit,y1+unit,fill='#f1e8d9',outline='',tags='walker')
        self.canvas.tag_raise('detail')
        self.status.configure(text=f'PATH {round(self.progress*100):02d}%')

    def stop_walk(self):
        if self.walk_job is not None:
            self.after_cancel(self.walk_job)
        self.walk_job = None
        self.target = None

    def step(self, direction):
        self.stop_walk()
        self.progress = max(0,min(1,self.progress+direction*.012))
        self.draw_character()
        return 'break'

    def walk_to(self, target):
        self.stop_walk()
        self.target = max(0,min(1,target))
        self.animate()

    def animate(self):
        self.walk_job = None
        if self.target is None:
            return
        delta = self.target-self.progress
        if abs(delta) <= .008:
            self.progress = self.target
            self.target = None
        else:
            self.progress += math.copysign(.008,delta)
        self.draw_character()
        if self.target is not None:
            self.walk_job = self.after(16,self.animate)

    def hit(self,x,y):
        if not self.stops:
            return None
        stop = min(self.stops,key=lambda s: math.dist((x,y),(s[2],s[3])))
        return stop if math.dist((x,y),(stop[2],stop[3])) <= stop[4] else None

    def on_hover(self,event):
        if self.selected is not None:
            return
        stop = self.hit(event.x,event.y)
        self.canvas.configure(cursor='hand2' if stop else '')
        if stop:
            self.show_detail(stop)
        else:
            self.canvas.delete('detail')

    def on_leave(self,_event):
        if self.selected is None:
            self.canvas.delete('detail')

    def on_click(self,event):
        self.canvas.focus_set()
        stop = self.hit(event.x,event.y)
        if stop:
            self.selected = stop
            self.walk_to(stop[1])
            self.show_detail(stop)
        else:
            self.clear_detail()
            if self.path:
                fraction,distance = self.path.nearest(event.x,event.y)
                if distance < 28:
                    self.walk_to(fraction)

    def clear_detail(self):
        self.selected = None
        self.canvas.delete('detail')

    def inspect_nearest(self,_event=None):
        if self.stops:
            stop = min(self.stops,key=lambda s:abs(s[1]-self.progress))
            self.selected = stop
            self.walk_to(stop[1])
            self.show_detail(stop)
        return 'break'

    def show_detail(self,stop):
        self.canvas.delete('detail')
        course,_,x,y,r = stop
        w,h = self.canvas.winfo_width(),self.canvas.winfo_height()
        box_w = min(300,w-20)
        # Keep the popup away from the flower and inside the canvas.
        left = x+r+12 if x+r+12+box_w < w else x-r-12-box_w
        left = max(8,min(w-box_w-8,left))
        top = max(8,min(h-116,y-45))
        color = course_color(course)
        self.canvas.create_rectangle(left,top,left+box_w,top+108,fill='#16151b',outline=color,tags='detail')
        self.canvas.create_text(left+14,top+11,text=course.code,anchor='nw',fill=color,font=('Consolas',10),tags='detail')
        self.canvas.create_text(left+14,top+31,text=course.name,anchor='nw',fill=INK,font=('Georgia',15),width=box_w-28,tags='detail')
        self.canvas.create_text(left+14,top+87,text=f'{course.start_time} – {course.end_time}  /  {course.day}',anchor='nw',fill=INK,font=('Consolas',10),tags='detail')

    def add_course(self):
        dialog = tk.Toplevel(self)
        dialog.title('Plant a course')
        dialog.configure(bg=BG)
        dialog.transient(self)
        dialog.grab_set()
        fields = [('Course name',''),('Course code',''),('Day',self.day),('Start time','09:00'),('End time','10:00')]
        entries = []
        for i,(label,value) in enumerate(fields):
            tk.Label(dialog,text=label,bg=BG,fg=INK,font=('Segoe UI',10)).grid(row=i,column=0,sticky='w',padx=16,pady=8)
            if label=='Day':
                entry = ttk.Combobox(dialog,values=DAYS,state='readonly',width=24)
                entry.set(value)
            else:
                entry = ttk.Entry(dialog,width=27)
                entry.insert(0,value)
            entry.grid(row=i,column=1,padx=16,pady=8)
            entries.append(entry)
        def save():
            try:
                course = Course(*(e.get() for e in entries))
                if not self.planner.add_course(course):
                    messagebox.showwarning('Schedule conflict','This course overlaps with an existing course.',parent=dialog)
                    return
            except ValueError as error:
                messagebox.showerror('Invalid input',str(error),parent=dialog)
                return
            dialog.destroy()
            self.change_day(course.day)
        self.button(dialog,'Plant course',save,True).grid(row=5,column=0,columnspan=2,pady=16)
        entries[0].focus_set()

    def close(self):
        self.stop_walk()
        if self.resize_job is not None:
            self.after_cancel(self.resize_job)
            self.resize_job = None
        self.destroy()
        if self.on_close:
            self.on_close()
