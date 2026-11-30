import miniworlds as mw

class Demo_41_flight_and_persecution(mw.World):
    def on_setup(self):
        self.player = mw.Circle((200,200), 20)
        self.flee = mw.Circle((100,100),20)
        self.flee.color = (0,255,0)
        self.chaser = mw.Circle((300,300),20)
        self.chaser.color = (255,0,0)
        self.chaser_speed = 1.1
        self.flee_speed = 1.1

    def act(self):
        position = self.mouse.get_position()
        if position:
            self.player.position = position
        v1 = mw.Vector.from_actors(self.player, self.chaser)
        v2 = - v1.normalize().multiply(self.chaser_speed)
        self.chaser.move_vector(v2)
        v1 = mw.Vector.from_actors(self.player, self.flee)
        if  v1.length() < 100:
            v2 = v1.normalize().multiply(self.flee_speed)
            self.flee.move_vector(v2)
