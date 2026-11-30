import miniworlds as mw
from classes.LevelBase import LevelBase


class Level4(LevelBase):
    def on_setup(self):
        super().on_setup()
        c = mw.Circle((20, 50), 10)
        p = mw.Point((100, 100))
        p.physics.simulation = None
        mw.Line((50, 210), (380, 210))
        c.physics.join(p)
        self.connect(c, p)
        self.selected_object = None
        self.start_marker.center = (100, 100)
        self.end_marker.center = (200, 200)
