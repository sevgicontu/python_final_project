"""Native preferences, staged until Save."""
from dataclasses import asdict
from ursina import Entity, camera, color
from core.storage import OPTIONS, Settings
from garden.friends import portrait
from ui.hud import ACTION, FIELD, MUTED, PANEL, button, rect, text


class SettingsPanel:
    def __init__(self, save):
        self.commit = save
        self.root = Entity(parent=camera.ui, enabled=False, z=-.30)
        rect(self.root,0,0,.64,.80,PANEL)
        rect(self.root,0,.40,.64,.002,color.rgb32(135,179,149))
        text(self.root,'Garden settings',-.266,.333,1.68,serif=True)
        button(self.root,'×',.261,.335,.05,self.close,size=1.15)
        self.controls = {}
        names = ('Graphics quality','Night palette','Flower brightness','Night sounds',
                 'Garden companion','Reduced motion','Larger text')
        for i,(key,name) in enumerate(zip(OPTIONS,names)):
            y = .244-i*.063
            text(self.root,name,-.265,y,.94)
            self.controls[key] = button(self.root,' ',.148,y,.239,lambda k=key:self.cycle(k),tint=FIELD)
        self.portraits = {}
        for i,kind in enumerate(OPTIONS['companion'][:3]):
            x = (i-1)*.137
            self.portraits[kind] = button(self.root,'',x,-.213,.116,lambda k=kind:self.choose(k),
                                          height=.094,tint=FIELD)
            portrait(self.root,kind,x,-.213,.084)
        self.feedback = text(self.root,'',-.266,-.286,.67,MUTED)
        button(self.root,'Cancel',-.19,-.336,.15,self.close)
        button(self.root,'Save settings',.153,-.336,.228,self.save,tint=ACTION)

    def open(self,settings):
        self.values = asdict(settings)
        self.feedback.text = ''
        self.root.enabled = True
        self.refresh()

    def refresh(self):
        for key,value in self.values.items():
            self.controls[key].text = ('On' if value else 'Off') if type(value) is bool else value
        for kind,hit in self.portraits.items():
            hit.color = ACTION if self.values['companion']==kind else FIELD
            hit.original_color = hit.color

    def cycle(self,key):
        values = OPTIONS[key]
        self.values[key] = values[(values.index(self.values[key])+1)%len(values)]
        self.refresh()

    def choose(self,kind):
        self.values['companion'] = kind
        self.refresh()

    def toggle_motion(self):
        self.cycle('reduced_motion')

    def close(self):
        self.root.enabled = False

    def save(self):
        try:
            self.commit(Settings(**self.values))
        except (OSError,ValueError) as error:
            self.feedback.text = str(error)[:54]
            return
        self.close()
