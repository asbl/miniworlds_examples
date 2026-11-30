import miniworlds as mw

class Demo_24_position(mw.World):
    def on_setup(self):
        self.size = (100,100)
        self.circle = mw.Circle((50,50), 20)

    def on_key_pressed_a(self):
        self.circle.x = self.circle.x - 1

    def on_key_pressed_d(self):
        self.circle.x = self.circle.x + 1
