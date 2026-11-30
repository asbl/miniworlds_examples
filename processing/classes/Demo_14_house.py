import miniworlds as mw

class Demo_14_house(mw.World):
    def on_setup(self):
        self.add_background((255,255,255))
        self.size = (400,200)
        r = mw.Rectangle.from_topleft((10,10), 100, 100)
        r.is_filled = True
        r.fill_color = (255, 0, 0)
        r.border = 3
        r.border_color = (255, 255,0)
