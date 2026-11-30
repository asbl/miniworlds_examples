import miniworlds as mw
from pathlib import Path

def brightness(r, g, b):
    return (int(r) + int(g) + int(b)) / 3

def in_array(arr, x, y):
    return 0 <= x < len(arr) and 0 <= y < len(arr[0])

def neighbour_cells(arr, x, y):
    neighbours = []
    for x0 in range(x-1, x+2):
        for y0 in range(y-1, y+2):
            if in_array(arr, x0, y0):
                neighbours.append(arr[x0][y0])
    return neighbours

class Demo_53_edge_detection(mw.World):
    def on_setup(self):
        self.size = (600,400)
        self.add_background(str(Path(__file__).resolve().parent.parent / "images/sunflower.jpg"))
        arr = self.background.to_colors_array()
        grey_arr = [row[:] for row in arr]
        for x in range(len(arr)):
            for y in range(len(arr[0])):
                grey_arr[x][y] = brightness(arr[x][y][0], arr[x][y][1], arr[x][y][2])
        for x in range(len(arr)):
            for y in range(len(arr[0])):
                neighbours = neighbour_cells(grey_arr, x, y)
                mean_neighbours = sum(neighbours) / len(neighbours)
                diff = grey_arr[x][y] - mean_neighbours
                if diff > 5:
                    arr[x][y] = (0, 0, 0)
                else:
                    arr[x][y] = (255, 255, 255)
        self.background.from_array(arr)
