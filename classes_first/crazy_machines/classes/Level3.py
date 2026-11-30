import miniworlds as mw
from classes.LevelBase import LevelBase
from classes.RectObjectFactory import RectObjectFactory


class Level3(LevelBase):
    def on_setup(self):
        super().on_setup()
        rect_factory = RectObjectFactory(self, 100)
        rect_factory.add_to_level(3)
        mw.Line((50, 150), (300, 175))
        mw.Line((50, 210), (380, 210))
        self.selected_object = rect_factory
        self.start_marker.center = (100, 100)
        self.end_marker.center = (200, 200)
