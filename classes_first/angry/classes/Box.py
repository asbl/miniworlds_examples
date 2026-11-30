import miniworlds as mw
from miniworlds import Actor


class Box(Actor):

    def on_setup(self):
        self.add_costume("images/box_blue.png")
        self.size = (40, 40)
        self.costume.orientation = 90
        self.physics.friction = 0.1
        self.physics.mass = 1
        # self.physics.size = (0.95, 0.95)
        
    def on_not_detecting_world(self):
        self.world.counter.inc()
        if self.world.counter.get_value() == 13:
            self.world.is_running = False
        self.remove()
