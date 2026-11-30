import miniworlds as mw

class Demo_08_arc(mw.World):
    def on_setup(self):
        self.size = (800, 600)
        a1 = mw.Arc.from_center((200, 200), 200, 200, 30, 242)
        a1.border = 4
