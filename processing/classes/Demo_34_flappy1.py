import miniworlds as mw

class Demo_34_flappy1(mw.World):
    def on_setup(self):
        self.size = (300, 200)
        self.rect = mw.Rectangle((280,120), 20, 80)

    def act(self):
        self.rect.x -= 1
        if self.rect.x == 0:
            self.rect.x = 280
