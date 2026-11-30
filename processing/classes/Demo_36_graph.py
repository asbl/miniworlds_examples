import miniworlds as mw

class Demo_36_graph(mw.World):
    def on_setup(self):
        self.size = (400, 400)
        for x in range(400):
            gl = 0.5*x + 50
            y = 400 - gl
            mw.Point((x, y))
