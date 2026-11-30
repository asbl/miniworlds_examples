import miniworlds as mw

class Demo_10_polygon(mw.World):
    def on_setup(self):
        self.size = (800, 600)
        mw.Polygon([(10,10), (100,100), (200,10)])
