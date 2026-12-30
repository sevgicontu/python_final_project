"""Picnic and Friends tabs for the local multi-profile demonstration."""
from ursina import Entity, InputField, camera, destroy
from core.picnic import DURATION
from core.time_mapping import format_time
from garden.friends import portrait
from ui.hud import ACTION, FIELD, MUTED, PANEL, DAYS, button, rect, text


class Social:
    def __init__(self, app):
        self.app = app
        self.book = app.book
        self.profiles = self.book.profiles
        self.root = Entity(parent=camera.ui, enabled=False, z=-.30)
        self.page = None
        self.field = None
        self.tab = 'picnic'
        self.target = None
        self.offset = 0

    @property
    def actor(self):
        return self.profiles.active

    def open(self):
        self.root.enabled = True
        self.day = self.app.weekday
        self.tab = 'picnic'
        self.target = None
        self.offset = 0
        self.draw()

    def close(self):
        if self.field is not None:
            self.field.active = False
        self.root.enabled = False

    def choose_tab(self, tab):
        self.tab = tab
        self.offset = 0
        self.draw()

    def switch(self, username):
        self.profiles.switch(username)
        self.target = None
        self.offset = 0
        self.refresh_garden()
        self.draw()

    def change(self, step):
        self.day = (self.day + step) % 7
        self.draw()

    def act(self, method, *args):
        try:
            method(self.actor, *args)
        except (OSError, ValueError) as exc:
            self.message.text = str(exc)[:78]
            return
        self.refresh_garden()
        self.draw()

    def refresh_garden(self):
        self.app.sync_visitors()
        if self.app.week_view.root.enabled:
            self.app.week_view.draw()

    def profile_action(self, action):
        value = self.field.text.strip()
        try:
            if action == 'create':
                self.profiles.register(value)
            else:
                self.profiles.switch(value)
        except (OSError, ValueError) as exc:
            self.message.text = str(exc)[:78]
            return
        self.target = None
        self.offset = 0
        self.refresh_garden()
        self.draw()
        self.message.text = 'Profile active: @' + self.actor

    def send_request(self):
        value = self.field.text.strip()
        self.act(self.profiles.request, value)

    def select_friend(self, name):
        self.target = name
        self.choose_tab('picnic')

    def move_page(self, step):
        self.offset = max(0, self.offset + step)
        self.draw()

    def goto(self):
        self.close()
        self.app.go_picnic()

    def draw(self):
        if self.field is not None:
            self.field.active = False
            self.field = None
        if self.page:
            destroy(self.page)
        p = self.page = Entity(parent=self.root)
        self.root.scale = min(1, camera.aspect_ratio / .82)
        rect(p, 0, 0, .74, .78, PANEL)
        text(p, 'Garden social', -.315, .333, 1.75, serif=True)
        button(p, '×', .304, .337, .048, self.close)
        text(p, 'LOCAL DEMO / One device. No online accounts or messages.', -.312, .278, .73, MUTED)
        button(p, 'Picnic', -.157, .217, .30, lambda: self.choose_tab('picnic'), tint=ACTION if self.tab=='picnic' else FIELD)
        button(p, 'Friends', .157, .217, .30, lambda: self.choose_tab('friends'), tint=ACTION if self.tab=='friends' else FIELD)
        text(p, 'Playing as @' + self.actor, -.312, .15, .72)
        rect(p, 0, .113, .626, .001)
        self.message = text(p, '', -.31, -.344, .73, MUTED)
        if self.tab == 'friends':
            self.draw_friends(p)
        else:
            self.draw_picnic(p)

    def draw_friends(self, p):
        text(p, 'Username', -.31, .077, .79, MUTED)
        self.field = InputField(parent=p, x=-.125, y=.024, z=-.05, scale=(.37,.049),
                                shader=None, color=FIELD, pressed_color=FIELD, character_limit=20)
        self.field.text_field.scale *= .64
        button(p, 'Add friend', .165, .024, .19, self.send_request, tint=ACTION)
        button(p, 'Create profile', -.157, -.043, .30, lambda: self.profile_action('create'), tint=FIELD)
        button(p, 'Switch profile', .157, -.043, .30, lambda: self.profile_action('switch'), tint=FIELD)
        text(p, 'Friends & requests', -.31, -.105, .89, serif=True)
        rows = self.profiles.connections(self.actor)
        pages = max(1, (len(rows)+2)//3)
        self.offset = min(self.offset, pages-1)
        for i, (name, status) in enumerate(rows[self.offset*3:self.offset*3+3]):
            y = -.163 - i*.05
            text(p, '@'+name, -.31, y, .8)
            if status == 'friend':
                button(p, 'Picnic invite', .207, y, .21, lambda n=name: self.select_friend(n), height=.039, tint=ACTION)
            elif status == 'received':
                button(p, 'Accept', .115, y, .14, lambda n=name: self.act(self.profiles.accept,n), height=.039, tint=ACTION)
                button(p, 'Decline', .265, y, .14, lambda n=name: self.act(self.profiles.dismiss,n), height=.039, tint=FIELD)
            else:
                text(p, 'Pending', .012, y, .74, MUTED)
                button(p, 'Cancel', .207, y, .21, lambda n=name: self.act(self.profiles.dismiss,n), height=.039, tint=FIELD)
        if not rows:
            text(p, 'No friends yet. Enter a registered username.', -.31, -.163, .78, MUTED)
        if pages > 1:
            button(p, '‹', -.09, -.303, .044, lambda: self.move_page(-1), height=.033)
            text(p, f'{self.offset+1} / {pages}', 0, -.303, .72, MUTED, align=0)
            button(p, '›', .09, -.303, .044, lambda: self.move_page(1), height=.033)
        self.message.text = 'Create or switch a profile to test both sides of a request.'

    def draw_picnic(self, p):
        actor = self.actor
        self.book.reconcile()
        inv = self.book.invite
        friends = self.profiles.friends(actor)
        if self.target not in friends:
            self.target = friends[0] if friends else None
        other_profile = (inv.recipient if inv.sender == actor else inv.sender) if inv and actor in (inv.sender,inv.recipient) else self.target
        if other_profile:
            self.switch_button = button(p, 'Switch to @'+other_profile, .196, .15, .255,
                                        lambda: self.switch(other_profile), size=.66, tint=FIELD)
        if inv:
            if actor not in (inv.sender, inv.recipient):
                self.message.text = 'Another local picnic is active. Switch to a participant to manage it.'
                return
            portrait(p, 'Rabbit', -.231, -.035, .177)
            text(p, 'Confirmed picnic' if inv.confirmed else 'Awaiting @'+inv.recipient, -.1, .036, 1.07, serif=True)
            text(p, DAYS[inv.day]+'   '+format_time(inv.start)+' – '+format_time(inv.start+DURATION), -.1, -.024, .89)
            text(p, 'Invitation from @'+inv.sender, -.1, -.079, .79, MUTED)
            other = actor == inv.recipient
            self.cancel_button = button(p, 'Decline' if other and not inv.confirmed else 'Cancel picnic', -.19, -.196, .221,
                                        lambda: self.act(self.book.cancel), tint=FIELD)
            if inv.confirmed:
                self.visit = button(p, 'Visit the picnic', .19, -.196, .231, self.goto, tint=ACTION)
            elif other:
                self.accept_button = button(p, 'Accept', .19, -.196, .231, lambda: self.act(self.book.accept), tint=ACTION)
            else:
                self.message.text = 'The recipient must accept. Switch profiles to try it.'
            return
        if not self.target:
            text(p, 'Add and accept a friend before planning a picnic.', -.31, .035, .88, MUTED)
            button(p, 'Open Friends', 0, -.08, .30, lambda: self.choose_tab('friends'), tint=ACTION)
            return
        text(p, 'Invite @'+self.target, -.31, .07, .92, serif=True)
        button(p, 'Change friend', .211, .07, .20, lambda: self.choose_tab('friends'), tint=FIELD)
        text(p, 'Demo free time / 30 min', -.312, .008, .83)
        button(p, '‹', .075, .008, .042, lambda: self.change(-1))
        text(p, DAYS[self.day], .196, .008, .8, align=0)
        button(p, '›', .312, .008, .042, lambda: self.change(1))
        self.slots = []
        for i,t in enumerate(self.book.slots(self.day)):
            self.slots.append(button(p, format_time(t), -.246+.123*(i%5), -.067-.06*(i//5), .112,
                                     lambda slot=t: self.act(self.book.send,self.day,slot,self.target), tint=ACTION))
        self.message.text = ('Choose a sample time to invite @'+self.target+'.' if self.slots else 'No demo free time. Try another day.')
