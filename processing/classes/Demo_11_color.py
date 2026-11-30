import miniworlds as mw

class Demo_11_color(mw.World):
    def on_setup(self):
        self.size = (350, 150)
        r = mw.Rectangle.from_topleft((10,10), 100, 100,)
        r.fill_color = (255, 0, 0)
        g = mw.Rectangle.from_topleft((120,10), 100, 100)
        g.fill_color = (0, 255,0)
        b = mw.Rectangle.from_topleft((230,10), 100, 100)
        b.fill_color = (0, 0 ,255)
