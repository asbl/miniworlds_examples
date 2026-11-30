import miniworlds as mw
from miniworlds_physics import PhysicsWorld as World
from classes.Arrow import Arrow
from classes.Plattform import Plattform
from classes.Box import Box


class MyWorld(World):
    birds = 0

    def on_setup(self):
        self.add_background("images/backgroundColorGrass.png")
        self.arrow = Arrow(position=(160, 250))
        self.plattform = Plattform(position=(600, 260), origin ="topleft")
        # row 1
        Box(position=(610, 220), origin ="topleft")
        Box(position=(655, 220), origin ="topleft")
        Box(position=(700, 220), origin ="topleft")
        Box(position=(745, 220), origin ="topleft")
        Box(position=(790, 220), origin ="topleft")
        # row 2
        Box(position=(630, 170), origin ="topleft")
        Box(position=(675, 170), origin ="topleft")
        Box(position=(720, 170), origin ="topleft")
        Box(position=(765, 170), origin ="topleft")
        # row 3
        Box(position=(640, 130), origin ="topleft")
        Box(position=(685, 130), origin ="topleft")
        Box(position=(730, 130), origin ="topleft")
        # row 4
        Box(position=(700, 90), origin ="topleft")
        self.counter = mw.Number((20, 20))
        self.counter.size = (100, 100)
        self.counter.physics.simulation = None
        self.shots = mw.Number((120, 260))
        self.shots.costume.font_size = 60
        self.shots.size = (200, 100)
        self.shots.physics.simulation = None
        self.is_running = True
