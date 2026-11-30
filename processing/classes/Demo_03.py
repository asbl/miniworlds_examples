import miniworlds as mw

class Demo_03(mw.World):
    def on_setup(self):
        self.size = (800, 600)
        mw.Line((10,10), (100, 200))
