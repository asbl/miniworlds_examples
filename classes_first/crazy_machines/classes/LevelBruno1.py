import miniworlds as mw
from classes.LevelBase import LevelBase
from classes.Base import Base
from classes.PinJointFactory import PinJointFactory
from classes.RectObjectFactory import RectObjectFactory
from classes.Wheel import Wheel


class LevelBruno1(LevelBase):
    def on_setup(self):
        super().on_setup()
        self.start_marker.center = (50, 50)
        # Obstacles
        Base((40, 60), (100, 100))
        Base((100, 100), (140, 100))
        Base((160, 120), (190, 145))
        Base((200, 200), (240, 155))
        Base((160, 240), (200, 240))
        Base((160, 365), (320, 350))
        r = mw.Rectangle((120, 80), 20, 20, origin="topleft")
        r.physics.density = 0.9
        r.physics.elasticity = 0.1
        c = mw.Circle((120, 5))
        c.physics.simulation = None
        # Objects
        pin_joint_factory = PinJointFactory(self, 75, c)
        pin_joint_factory.add_to_level(1)
        rect_factory = RectObjectFactory(self, 50)
        rect_factory.add_to_level(2)
        w = Wheel((240, 280), 70, 3)
        self.end_marker.center = (200, 350)
