import miniworlds as mw

class Demo_06_ellipse(mw.World):
    def on_setup(self):
        self.size = (800, 600)
        mw.Ellipse((100, 100), 20, 100)
