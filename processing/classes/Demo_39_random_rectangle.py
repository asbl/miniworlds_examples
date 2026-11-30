import miniworlds as mw

from random import randint

class Demo_39_random_rectangle(mw.World):
    def on_setup(self):
        WIDTH = 600
        HEIGHT = 400
        self.size = (WIDTH, HEIGHT)
        self.add_background((235, 215, 182))
        for _ in range(200):
            x = randint(15, WIDTH -15)
            y = randint(10, HEIGHT - 15)
            w = randint(10, 50)
            h = randint(10,50)
    
            rect = mw.Rectangle((x, y), w, h)
    
            r = randint(10, 200)
            g = randint(10, 200)
            b = randint(10, 200)
            alpha = 0.7 * 255
    
            rect.color = (r, g, b, alpha)
