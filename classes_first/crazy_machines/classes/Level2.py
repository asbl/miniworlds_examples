import miniworlds as mw
from classes.LevelBase import LevelBase
from classes.LineFactory import LineFactory


class Level2(LevelBase):
    def on_setup(self):
        super().on_setup()
        line_factory = LineFactory(self, 100)
        line_factory.add_to_level(3)
        mw.Line((50, 150), (300, 175))
        self.selected_object = line_factory
        self.start_marker.center = (100, 100)
        self.end_marker.center = (200, 200)
