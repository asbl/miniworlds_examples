from miniworlds import *

world = World(600,400)
world.add_background("images/sunflower.jpg")
arr = world.background.to_colors_array()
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
world.background.from_array(arr)
world.run()
