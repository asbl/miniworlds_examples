import miniworlds as mw

class Demo_45_rectangles2(mw.World):
    def on_setup(self):
        self.size = (100, 100)
        self.border = None
        for x in range(0, 100, 10):
            for y in range(0, 100, 10):
                self.draw.fill((x+y) * 1.4)
                self.draw.stroke(None)
                r = mw.Rectangle((x, y), 10, 10)
