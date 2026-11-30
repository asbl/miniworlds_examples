import miniworlds as mw

class Demo_51_background_to_array_2(mw.World):
    def on_setup(self):
        arr = self.background.to_colors_array()
        print(arr)
        for x in range(len(arr)):
            for y in range(len(arr[0])):
                arr[x][y][0] = ((x +1 ) / self.width) * 255
                arr[x][y][1] = ((y +1 ) /self.width) * 255
        self.background.from_array(arr)
