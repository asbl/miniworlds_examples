import miniworlds as mw

class Demo_27_moving(mw.World):
    def on_setup(self):
        self.size = (100,100)
        self.c = mw.Circle((0,50), 20)

    def act(self):
        self.c.x = self.c.x + 1
