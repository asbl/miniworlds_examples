import miniworlds as mw

class Demo_35_for_loop(mw.World):
    def on_setup(self):
        self.size = (200, 200)
        for i in range(4):
            mw.Circle((20 + 50 * i, 50), 20)
