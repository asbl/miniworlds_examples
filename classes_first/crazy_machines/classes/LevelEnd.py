import miniworlds as mw
from classes.LevelBase import LevelBase


class LevelEnd(LevelBase):
    def on_setup(self):
        super().on_setup()
        self.win()
