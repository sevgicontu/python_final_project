"""Local roles deliberately labelled as a simulation."""
from sqlite3 import Error
from ursina import Entity, camera, destroy
from core.picnic import PEOPLE, DURATION
from core.time_mapping import format_time
from garden.friends import portrait
from ui.hud import ACTION, FIELD, MUTED, PANEL, DAYS, button, rect, text


class Social:
    def __init__(self, app):
        self.app = app
        self.book = app.book
        self.root = Entity(parent=camera.ui,enabled=False,z=-.30)
        self.page = None

    def open(self):
        self.root.enabled = True
        self.day = self.app.weekday
        self.role = 0
        self.draw()

    def close(self):
        self.root.enabled = False

    def switch(self):
        self.role = 1-self.role
        self.draw()

    def change(self,step):
        self.day = (self.day+step)%7
        self.draw()

    def act(self,method,*args):
        try:
            method(PEOPLE[self.role],*args)
        except (Error,ValueError) as exc:
            self.message.text = str(exc)[:60]
            return
        self.app.sync_visitors()
        if self.app.week_view.root.enabled:
            self.app.week_view.draw()
        self.draw()

    def goto(self):
        self.close()
        self.app.go_picnic()

    def draw(self):
        if self.page:
            destroy(self.page)
        p = self.page = Entity(parent=self.root)
        rect(p,0,0,.74,.62,PANEL)
        text(p,'Garden picnic',-.315,.244,1.75,serif=True)
        button(p,'×',.304,.25,.048,self.close)
        text(p,'LOCAL DEMO   /   One device, two roles. No messages sent.',-.312,.183,.77,MUTED)
        text(p,'Playing as   '+PEOPLE[self.role],-.312,.111,1.)
        self.switch_button = button(p,'Switch to '+PEOPLE[1-self.role],.196,.111,.228,self.switch,tint=FIELD)
        rect(p,0,.059,.626,.001)
        self.message = text(p,'',-.31,-.267,.74,MUTED)
        inv = self.book.invite
        if inv:
            portrait(p,'Rabbit',-.231,-.07,.177)
            text(p,'Confirmed picnic' if inv.confirmed else 'Awaiting '+PEOPLE[1-PEOPLE.index(inv.sender)],
                 -.1,-.006,1.18,serif=True)
            text(p,DAYS[inv.day]+'   '+format_time(inv.start)+' – '+format_time(inv.start+DURATION),
                 -.1,-.064,.89)
            text(p,'Invitation from '+inv.sender,-.1,-.111,.79,MUTED)
            other = PEOPLE[self.role] != inv.sender
            self.cancel_button = button(p,'Decline' if other and not inv.confirmed else 'Cancel picnic',
                   -.19,-.196,.221,lambda:self.act(self.book.cancel),tint=FIELD)
            if inv.confirmed:
                self.visit = button(p,'Visit the picnic',.19,-.196,.231,self.goto,tint=ACTION)
            elif other:
                self.accept_button = button(p,'Accept',.19,-.196,.231,
                       lambda:self.act(self.book.accept),tint=ACTION)
            else:
                self.message.text = 'The other profile must accept. Switch roles to try it.'
            return
        text(p,'Shared free time   /   30 min',-.312,.008,.89)
        button(p,'‹',.075,.008,.042,lambda:self.change(-1))
        text(p,DAYS[self.day],.196,.008,.8,align=0)
        button(p,'›',.312,.008,.042,lambda:self.change(1))
        self.slots = []
        for i,t in enumerate(self.book.slots(self.day)):
            self.slots.append(button(p,format_time(t),-.246+.123*(i%5),-.067-.06*(i//5),.112,
                   lambda slot=t:self.act(self.book.send,self.day,slot),tint=ACTION))
        self.message.text = ('Select a time to invite '+PEOPLE[1-self.role]+'. Sending counts as your approval.'
                             if self.slots else 'No shared free time. Try another day.')
