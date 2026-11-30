import miniworlds as mw
from miniworlds import Actor


class Bird(Actor):

    def on_setup(self):
        self.add_costume("images/fly.png")
        self.size = (60, 60)
        self.costume.orientation = 180
        self.physics.size = (0.8, 0.8)
        self.physics.shape_type = "circle"
        self.flip_x()

    def on_detecting_borders(self, borders):
        if "bottom" in borders or "left" in borders:
            self.world.is_running = False
            self.world.reset()



    def on_detecting_pipe(self, pipe):
        self.world.is_running = False
        self.world.reset()

    def on_key_down_space(self):
        self.set_velocity_y(-300)
        if self.world.is_running is False:
            self.world.is_running = True
