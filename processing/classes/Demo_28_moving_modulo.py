import miniworlds as mw

class Demo_28_moving_modulo(mw.World):
    def on_setup(self):
        self.size = (100,100)
        self.c = mw.Circle((0,50), 20)
        self.x = 0

    def act(self):
        self.c.x = self.x % 100
        self.x = self.x + 1
