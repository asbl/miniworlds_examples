import miniworlds as mw
from miniworlds import Circle


class Ball(Circle):

    def on_setup(self):
        self.color = (255, 255, 255)
        self.direction = 30
        self.size = (30, 30)
        self.position = (400, 200)
        self.physics.mass = 1
        self.physics.elasticity = 1
        self.physics.friction = 0

    def on_begin_simulation(self):
        self.impulse(160, 2500)

    def on_touching_line(self, line, collision):
        if line == self.world.left:
            self.world.points_right.inc()
        if line == self.world.right:
            self.world.points_left.inc()
        if self.world.points_right.get_value() == 11:
            mw.Text((300, 250), "Rechts gewinnt!")
            self.world.stop()
        elif self.world.points_left.get_value() == 11:
            mw.Text((300, 250), "Links gewinnt!")
            self.world.stop()
