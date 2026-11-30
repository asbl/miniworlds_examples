import miniworlds as mw
from miniworlds import Actor
from classes.Bird import Bird


class Arrow(Actor):

    def on_setup(self):
        self.size = (30, 30)
        self.add_costume("images/tank_arrowFull.png")
        self.orientation = -90
        self.direction = 90
        self.costume.is_scaled = True
        self.physics.simulation = "manual"


    def on_key_pressed(self, keys):
        if "w" in keys:
            self.turn_left(2)
        elif "s" in keys:
            self.turn_right(2)

    def on_key_down(self, keys):
        if self.world.is_running:
            if "space" in keys:
                Bird(position=self.position)
        else:
            if "space" in keys:
                self.world.reset()
