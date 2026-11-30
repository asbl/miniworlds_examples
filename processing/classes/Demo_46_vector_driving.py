import miniworlds as mw

class Demo_46_vector_driving(mw.World):
    def on_setup(self):
        self.player = mw.Rectangle.from_topleft((230,350),20, 40)
        self.player.limit = 5
        self.player.speed = 1
        self.player.vector = mw.Vector(1,0)
        self.obstacles = []
        self.obstacles.append(mw.Rectangle.from_center((200,200),200,200))
        self.obstacles.append(mw.Rectangle.from_topleft((180,300),20,100))
        self.goal = mw.Rectangle.from_topleft((160,300),20,100)
        self.goal.color = (0,255,0)

    def act(self):
        self.player.direction = self.player.vector
        self.player.vector.limit(self.player.limit)
        self.player.move_vector(self.player.vector)
        hit = self.player.detect()
        if hit in self.obstacles or not self.player.is_inside_world():
            mw.Text((50,50), "Kaboom!")
            self.stop()
        elif hit == self.goal:
            mw.Text((50,50), f"Success! Time: {self.frame}")
            self.stop()

    def on_key_pressed_a(self):
        self.player.vector.rotate(-5)

    def on_key_pressed_d(self):
        self.player.vector.rotate(5)

    def on_key_pressed_w(self):
        self.player.speed += 0.01
        self.player.vector.multiply(self.player.speed)

    def on_key_pressed_s(self):
        self.player.speed -= 0.01
        self.player.vector.multiply(self.player.speed)
