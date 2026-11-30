import miniworlds as mw

import random

def is_left(obj):
    if obj.center[0] <= 200:
        return True
    else:
        return False

class Demo_40_is_left(mw.World):
    def on_setup(self):
        self.size = (400, 50)
        for i in range(20):
            x = random.randint(0,400)
            y = 25
            c = mw.Circle((x, y), 10)
            if is_left(c):
                c.color = (255,0,0)
