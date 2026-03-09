from object import Object
from pyglm import glm

class Plane(Object):
    def __init__(self, point, normal, color):
        self.point = point
        self.normal = normal 
        self.color = color
        self.D = glm.dot(self.point, self.normal)
    
    def hit(self, ray, t_min, t_max):
        denom = glm.dot(ray.direction, self.normal)
        if abs(denom) < 1e-6:
            return None
        t = (self.D - glm.dot(ray.origin, self.normal)) / denom
        if t >= t_min and t <= t_max:
            return t
        
        return None
    
    def getColor(self, hitPoint):
        return self.color
    
    def getNormal(self, hitPoint):
        return self.normal