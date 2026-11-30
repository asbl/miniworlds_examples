from miniworlds import World, Actor, Line

# Mit linker Maustaste ziehen = Freihand zeichnen; Farbe unten auswählen.

draw_color = (0,0,0)

world = World(600, 400)
color_red = Actor((0,360), origin = "topleft")
color_red.color = (255,0,0)

color_blue = Actor((40,360), origin = "topleft")
color_blue.color = (0,0,255)

color_green = Actor((80,360), origin = "topleft")
color_green.color = (0,255,0)

last_mouse_pos = None

def select_color(actor):
    global draw_color
    draw_color = actor.color
    for swatch in (color_red, color_blue, color_green):
        swatch.border = 3 if swatch is actor else 0

@world.register
def on_mouse_motion(self, pos):
    global last_mouse_pos
    if world.mouse.is_mouse_left_pressed() and last_mouse_pos and pos[1] < 350:
        l = Line(last_mouse_pos, pos)
        l.stroke_color = draw_color
        l.border = 3
        l.static = True
    last_mouse_pos = pos if pos[1] < 350 else None

@world.register
def on_mouse_left_down(self, pos):
    global last_mouse_pos
    last_mouse_pos = pos if pos[1] < 350 else None

@world.register
def on_mouse_left_up(self, pos):
    global last_mouse_pos
    last_mouse_pos = None

@color_red.register
def on_clicked(self, mouse_pos):
    select_color(color_red)

@color_blue.register
def on_clicked(self, mouse_pos):
    select_color(color_blue)

@color_green.register
def on_clicked(self, mouse_pos):
    select_color(color_green)

world.run()
