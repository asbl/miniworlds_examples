import miniworlds as mw

class Demo_37_for_loop_nested(mw.World):
    def on_setup(self):
        self.size = (200, 200)
        for i in range(4):
            for j in range(4):
                mw.Circle((20 + 50 * i, 20 + 50 * j), 20)
