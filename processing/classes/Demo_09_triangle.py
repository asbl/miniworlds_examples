import miniworlds as mw

class Demo_09_triangle(mw.World):
    def on_setup(self):
        self.size = (800, 600)
        r = mw.Rectangle((10,10), 100, 100)
        t = mw.Triangle((100,100), (50,100), (100,30))
        r.fill_color = (255, 0, 0)
        t.fill_color = (255, 255, 0)
