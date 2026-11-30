import miniworlds as mw

class Demo_05_rectangle(mw.World):
    def on_setup(self):
        self.size = (800, 600)
        mw.Rectangle((100, 100), 20, 100)
