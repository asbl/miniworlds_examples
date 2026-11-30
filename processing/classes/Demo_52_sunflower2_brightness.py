import miniworlds as mw
from pathlib import Path

def brightness(r, g, b):
    return (int(r) + int(g) + int(b)) / 3

class Demo_52_sunflower2_brightness(mw.World):
    def on_setup(self):
        self.size = (600,400)
        self.add_background(str(Path(__file__).resolve().parent.parent / "images/sunflower.jpg"))
        arr = self.background.to_colors_array()
        for x in range(len(arr)):
            for y in range(len(arr[0])):
                arr[x][y] = brightness(arr[x][y][0], arr[x][y][1], arr[x][y][2])
        self.background.from_array(arr)
