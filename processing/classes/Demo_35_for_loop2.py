import miniworlds as mw

class Demo_35_for_loop2(mw.World):
    def on_setup(self):
        self.size = (200, 50)
        for i in range(4):
            rect = mw.Rectangle((50 * i, 0), 50, 50)
            if i % 2 == 0:
                rect.color = (255,0,0, 255)
            else:
                rect.color = (255, 255, 255, 255)
