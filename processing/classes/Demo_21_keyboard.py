import miniworlds as mw

class Demo_21_keyboard(mw.World):
    def on_setup(self):
        self.size = (200,200)

    def on_key_down_a(self):
        a = mw.Ellipse.from_center((100, 100), 100, 100) 
        a.fill_color = (255, 0, 0)

    def on_key_down_b(self):
        a = mw.Ellipse.from_center((100, 100), 100, 100) 
        a.fill_color = (0, 255, 0)
