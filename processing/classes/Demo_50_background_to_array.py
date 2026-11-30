import miniworlds as mw

class Demo_50_background_to_array(mw.World):
    def on_setup(self):
        arr = self.background.to_colors_array()
        for i in range(0, len(arr),2 ):
            for j in range(len(arr[0])):
                arr[i][j][0] = 0
        print(arr)
        self.background.from_array(arr)
