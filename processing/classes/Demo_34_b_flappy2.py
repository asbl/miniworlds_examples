import miniworlds as mw

class Demo_34_b_flappy2(mw.World):
    def on_setup(self):
        self.size = (300, 200)
        self.rect = mw.Rectangle((280,120), 20, 80)
        self.ball = mw.Circle((20,50),20)
        self.velocity = 1

    def act(self):
        self.rect.x -= 1
        if self.rect.x == 0:
            self.rect.x = 280
        self.ball.y += self.velocity
        if self.frame % 10 == 0:
            self.velocity += 1
