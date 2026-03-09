from object import Object
from pyglm import glm
import math

class Sphere(Object):
    
    def __init__(self, center, radius, color, ior=1.5):
        self.center = center
        self.radius = radius
        self.color = color
        self.ior = ior

    
    def hit(self, ray, t_min, t_max):
        oc = ray.origin - self.center
        a = 1.0  
        b = 2.0 * glm.dot(ray.direction, oc)
        c = glm.dot(oc, oc) - self.radius * self.radius
        delta = b * b - 4 * a * c
        
        if delta < 0:
            return None

        sqrt_discriminant = math.sqrt(delta)
        t0 = (-b - sqrt_discriminant) / (2.0 * a)
        t1 = (-b + sqrt_discriminant) / (2.0 * a)

        if t0 >= t_min and t0 <= t_max:
            return t0

        if t1 >= t_min and t1 <= t_max:
            return t1

        return None
    
    def getColor(self, hitPoint):
        return self.color
    
    def getNormal(self, hitPoint):
        return glm.normalize(hitPoint - self.center)