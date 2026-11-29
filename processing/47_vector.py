from miniworlds import *
world = World()
center = Vector(200, 200)

@world.register
def act(self):
    m_vec = Vector(world.mouse.x(), world.mouse.y())
    m_vec = m_vec - center
    m_vec.normalize()
    m_vec = m_vec * 100
    m_vec = m_vec + center
    Line((center.x, center.y),(m_vec.x,m_vec.y))
    
world.run()
