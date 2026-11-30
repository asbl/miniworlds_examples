import miniworlds as mw
from classes.LevelBase import LevelBase
from classes.PinJointFactory import PinJointFactory


class Level9(LevelBase):
    def on_setup(self):
        super().on_setup()
        self.start_marker.center = (290, 150)
        mw.Line((280, 160), (10, 50))
        mw.Line((280, 160), (380, 160))
        self.end_marker.center = (20, 0)
        c = mw.Circle((290, 50), 10)
        c.physics.simulation = None
        pinjoin_obj = PinJointFactory(self, 100, c)
        pinjoin_obj.add_to_level(1)
