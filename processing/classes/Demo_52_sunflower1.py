import miniworlds as mw
from pathlib import Path

class Demo_52_sunflower1(mw.World):
    def on_setup(self):
        self.size = (600,400)
        self.add_background(str(Path(__file__).resolve().parent.parent / "images/sunflower.jpg"))
        arr = self.background.to_colors_array()
        constant = 1
        for x in range(len(arr)):
            for y in range(len(arr[0])):
                # A for-loop variable is only a copy of the channel value. The changed
                # channels have to be written back into the pixel explicitly.
                channels = []
                for color in arr[x][y]:
                    color = color * constant
                    channels.append(min(255, color))
                arr[x][y] = tuple(channels)
        self.background.from_array(arr)
