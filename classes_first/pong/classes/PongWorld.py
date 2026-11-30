import miniworlds as mw
from miniworlds_physics import PhysicsWorld as World
from classes.Paddle import Paddle
from classes.Border import Border
from classes.Ball import Ball


class PongWorld(World):

    def on_setup(self):
        self.debug = False
        self.add_background((100, 0, 0, 255))
        self.damping = 1
        self.gravity = 0, 0
        self.player1 = Paddle((10, 130), width=10, height=80)
        self.player2 = Paddle((740, 280), width=10, height=80)
        self.left = Border((0, 0), (0, 600))
        self.top = Border((0, 0), (800, 0))
        self.right = Border((795, 0), (795, 600))
        self.bottom = Border((0, 595), (800, 595))
        self.points_left = mw.Number((100, 100))
        self.points_left.number = 0
        self.points_left.size = (200, 200)
        self.points_left.physics.simulation = None
        self.points_right = mw.Number((600, 100))
        self.points_right.number = 0
        self.points_right.size = (200, 200)
        self.points_right.physics.simulation = None
        self.ball = Ball((295, 5))

    def on_key_pressed_w(self):
        self.player1.move_in_direction("up")

    def on_key_pressed_s(self):
        self.player1.move_in_direction("down")

    def on_key_pressed_u(self):
        self.player2.move_in_direction("up")

    def on_key_pressed_j(self):
        self.player2.move_in_direction("down")

    def on_key_down_space(self):
        self.reset()
