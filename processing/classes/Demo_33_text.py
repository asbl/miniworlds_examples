import miniworlds as mw

class Demo_33_text(mw.World):
    def on_setup(self):
        self.size = (600,300)
        text = mw.Text.from_topleft((200,100), "Hello World")
        text.border = 1
        text.font_size = 100
        text.direction = 5
