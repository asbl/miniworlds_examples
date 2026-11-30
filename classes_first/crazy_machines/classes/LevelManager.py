import miniworlds as mw
from classes.Level1 import Level1
from classes.Level2 import Level2
from classes.Level3 import Level3
from classes.Level4 import Level4
from classes.Level5 import Level5
from classes.Level6 import Level6
from classes.Level7 import Level7
from classes.Level8 import Level8
from classes.Level9 import Level9
from classes.LevelBruno1 import LevelBruno1
from classes.LevelEnd import LevelEnd


class LevelManager:
    def __init__(self):
        """Create all levels in their intended order."""
        self.levels = [
            Level1(self),
            Level2(self),
            Level3(self),
            Level4(self),
            Level5(self),
            Level6(self),
            Level7(self),
            Level8(self),
            Level9(self),
            LevelBruno1(self),
            LevelEnd(self),
        ]
        self.actual_level = 0

    def next_level(self):
        next_level = self.actual_level + 1
        if next_level < len(self.levels):
            self.get_current().layout.switch_world(self.levels[next_level])
            self.actual_level = next_level

    def first_level(self):
        self.get_current().layout.switch_world(self.levels[0])
        self.actual_level = 0

    def get_current(self):
        return self.levels[self.actual_level]

    def same_level(self):
        self.get_current().layout.switch_world(self.levels[self.actual_level], reset = True)
