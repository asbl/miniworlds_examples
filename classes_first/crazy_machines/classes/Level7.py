import miniworlds as mw
from classes.LevelBase import LevelBase
from classes.LineFactory import LineFactory
from classes.Marble import Marble


class Level7(LevelBase):
    def on_setup(self):
        super().on_setup()
        line_obj = LineFactory(self, 100)
        line_obj.add_to_level(1)
        self.selected_object = line_obj
        self.start_marker.center = (50, 50)
        mw.Line((30, 85), (120, 120))
        self.end_marker.center = (350, 350)
        p = mw.Point((120, 120))
        p.physics.simulation = None
        line = mw.Line((120, 120), (160, 120))
        c = Marble((130, 100))
        c.physics.density = 0.5
        r = mw.Rectangle((280, 100), 10, 10)
        r.physics.density = 0.1
        mw.Line((180, 360), (370, 360))
