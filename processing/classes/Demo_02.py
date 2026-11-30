import miniworlds as mw

class Demo_02(mw.World):
    def on_setup(self):
        self.size = (800, 600)
        point = mw.Point((10,10))
        point.radius = 5
