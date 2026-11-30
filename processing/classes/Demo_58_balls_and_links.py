import miniworlds as mw

from random import uniform

class Demo_58_balls_and_links(mw.World):
    class Ball(mw.Circle):

        def on_setup(self):
            self.max_w = self.world.width
            self.max_h = self.world.height
            self.position = uniform(5, self.max_w-5), uniform(5, self.max_h -5)
            self.speed = mw.Vector(uniform(-2, 2), uniform(-2,2))

        def act(self):
            self.position = (self.x + self.speed.x, self.y + self.speed.y)
            if self.x < 5 or self.x > self.max_w - 5:
                self.speed.x *= -1
            if self.y < 5 or self.y > self.max_h - 5:
                self.speed.y *= -1

    class Connector(mw.Line):

        def __init__(self, b1, b2):
            super().__init__((0,0),(1,1))
            self.b1 = b1
            self.b2 = b2

        def act(self):
            self.start_position = self.b1.center
            self.end_position = self.b2.center

    def on_setup(self):
        self.size = (100, 100)
        balls = []
        for i in range(5):
            balls.append(self.Ball())
        self.Connector(balls[0], balls[1])
