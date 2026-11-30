import miniworlds as mw

class Demo_19_mousepos(mw.World):
    def on_setup(self):
        self.add_background((226, 238, 214))

    def act(self):
        if not self.mouse.position:
            return
        print("act::", self.mouse.position)
        c = mw.Circle(self.mouse.position, 40)
        c.color = (255,255,255, 100)
        c.border = None
