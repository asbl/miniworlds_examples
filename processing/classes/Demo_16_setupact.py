import miniworlds as mw

class Demo_16_setupact(mw.World):
    def on_setup(self):
        self.size = (120,210)
        print("setup")

    def act(self):
        print("act")
