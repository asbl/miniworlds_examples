import miniworlds as mw

class Demo_12_border(mw.World):
    def on_setup(self):
        self.size = (350, 150)
        r = mw.Rectangle.from_topleft((10,10), 100, 100)
        r.is_filled = False
        r.border = 10
        r.border_color = (0, 255,0)
