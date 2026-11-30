import miniworlds as mw

class Demo_15_house2(mw.World):
    def on_setup(self):
        self.size = (120,210)
        mw.Rectangle.from_topleft((10,100), 100, 100)
        mw.Triangle((10,100), (60, 50), (110, 100))
