import miniworlds as mw

class Demo_47_vector(mw.World):
    def on_setup(self):
        self.center = mw.Vector(200, 200)

    def act(self):
        m_vec = mw.Vector(self.mouse.x(), self.mouse.y())
        m_vec = m_vec - self.center
        m_vec.normalize()
        m_vec = m_vec * 100
        m_vec = m_vec + self.center
        mw.Line((self.center.x, self.center.y),(m_vec.x,m_vec.y))
