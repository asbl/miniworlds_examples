import miniworlds as mw

class rectangles(mw.World):
    def on_setup(self):
        self.size = (100, 100)
        self.border = None
        for x in range(0, 100, 10):
            for y in range(0, 100, 10):
                r = mw.Rectangle((x, y), 10, 10)
                color = int((x+y) * 1.4)
                r.color = (color, color, color)
                r.border = None
