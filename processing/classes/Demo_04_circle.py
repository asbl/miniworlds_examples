import miniworlds as mw

class Demo_04_circle(mw.World):
    def on_setup(self):
        self.size = (800, 600)
        mw.Circle((400,300), 20)
