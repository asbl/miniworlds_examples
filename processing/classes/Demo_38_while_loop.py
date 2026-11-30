import miniworlds as mw

import random

class Demo_38_while_loop(mw.World):
    def on_setup(self):
        self.size = (255, 60)
        x = 0
        while x < 255:
            c = mw.Circle((x, 30), 20)
            c.color = (x,0,0,random.randint(0,255))
            x = x + random.randint(10,50)
