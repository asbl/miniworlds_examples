import miniworlds as mw

class Demo_21_mousepressed(mw.World):
    def on_setup(self):
        self.size = (200,200)

    def act(self):
        mouse_position = self.mouse.get_position()
        if mouse_position:
            mw.Ellipse(mouse_position, 10, 10)

    def on_mouse_left(self, position):
        self.draw.fill_color = (255, 0, 0)

    def on_mouse_right(self, position):
        self.draw.fill_color = (255, 255, 255)
