import miniworlds as mw

class Demo_48_vector_accelerate(mw.World):
    def on_setup(self):
        self.mover = mw.Circle()
        self.mover.velocity = mw.Vector(0, 0)
        self.mover.topspeed = 10

    def act(self):
        mouse_vec = mw.Vector(self.mouse.x(), self.mouse.y())
        location = mw.Vector.from_position(self.mover.position)
        acceleration = mouse_vec - location
        acceleration = acceleration.normalize() * 2
        self.mover.velocity = self.mover.velocity + acceleration
        self.mover.velocity.limit(self.mover.topspeed)
        self.mover.move_vector(self.mover.velocity)
