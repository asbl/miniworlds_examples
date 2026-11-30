import miniworlds as mw
from classes.LevelBase import LevelBase
from classes.PinJointFactory import PinJointFactory


class Level5(LevelBase):
    def on_setup(self):
        super().on_setup()
        c = mw.Circle((300, 100), 10)
        pin_joint_factory = PinJointFactory(self, 100, c)
        c.physics.simulation = None
        pin_joint_factory.add_to_level(1)
        mw.Line((50, 120), (190, 150))
        mw.Line((150, 190), (400, 190))
        self.selected_object = pin_joint_factory
        self.start_marker.center = (100, 100)
        self.end_marker.center = (200, 180)
