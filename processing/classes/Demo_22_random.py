import miniworlds as mw

import random

class Demo_22_random(mw.World):
    def on_setup(self):
        self.size = (200,200)

    def on_key_down_a(self):
        a = mw.Ellipse.from_center((100, 100), 100, 100) 
        a.fill_color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
