import miniworlds as mw

class Demo_26_globallocal2(mw.World):
    def on_setup(self):
        self.size = (100,100)
        self.a = 3

    def on_key_pressed_a(self):
        self.a = self.a + 1
        print(self.a)
