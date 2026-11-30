import miniworlds as mw

class Demo_07_ellipse_from_center(mw.World):
    def on_setup(self):
        self.size = (100, 200)
        mw.Ellipse.from_center((50, 100), 100, 200)
