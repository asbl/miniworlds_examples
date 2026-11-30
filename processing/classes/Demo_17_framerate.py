import miniworlds as mw

class Demo_17_framerate(mw.World):
    def on_setup(self):
        self.size = (120,210)
        self.fps = 1
        self.tick_rate = 3

    def act(self):
        print(self.frame)
