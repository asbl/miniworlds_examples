import miniworlds as mw

class Demo_49_string_handling(mw.World):
    def on_setup(self):
        text = mw.Text((20,20), "center")
        text.x = (400 - text.size[0]) / 2
        print(text.size)
