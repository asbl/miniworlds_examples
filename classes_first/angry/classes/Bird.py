import miniworlds as mw
from miniworlds import Actor


class Bird(Actor):

    def on_setup(self):
        self.add_costume("images/fly.png")
        self.physics.mass = 5
        self.physics.friction = 1
        self.physics.elasticity = 0
        self.physics.shape_type = "circle"
        self.orientation = 180
        self.flip_x()
        self.size = (40, 40)
        self.static = True

        
    def on_begin_simulation(self):
        direction = self.world.arrow.direction
        power = 10000
        self.impulse(direction, power)
        self.world.shots.inc()

    def act(self):
        borders = self.detect_borders()
        if "bottom" in borders or "right" in borders:
            self.remove()
