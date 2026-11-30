import miniworlds as mw
from classes.LevelBase import LevelBase
from classes.LineFactory import LineFactory
from classes.Marble import Marble


class Level8(LevelBase):
    def on_setup(self):
        super().on_setup()
        line_factory = LineFactory(self, 40)
        line_factory.add_to_level(3)
        self.selected_object = line_factory
        self.start_marker.center = (200, 200)
        mw.Line((180, 180), (180, 300))
        mw.Line((300, 260), (400, 260))
        self.end_marker.center = (350, 250)
        c = Marble((300, 250))
