from miniworlds import *

world = World(600,400)
world.add_background("images/sunflower.jpg")
arr = world.background.to_colors_array()
# Store one brightness value per pixel alongside the RGB image.
grey_arr = [[0 for _ in row] for row in arr]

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

world.background.from_array(arr)
world.run()
