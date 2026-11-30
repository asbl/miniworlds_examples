import miniworlds as mw

class Demo_44_rectangles(mw.World):
    def on_setup(self):
        self.size = (100, 100)
        self.border = None
        for x in range(0, 100, 10):
            for y in range(0, 100, 10):
                r = mw.Rectangle((x, y), 10, 10)
                r.color = ((x+y) * 1.4,(x+y) * 1.4,(x+y) * 1.4)
                r.border = None
