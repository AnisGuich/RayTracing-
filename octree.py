from pyglm import glm
import sys

from basic_material import BasicMaterial
from object import Object
from plan import Plane

def ray_hit_aabb(ray, bmin, bmax, t_min, t_max):
    o = ray.origin
    d = ray.direction

    for axis in ["x", "y", "z"]:
        o_a = getattr(o, axis)
        d_a = getattr(d, axis)
        min_a = getattr(bmin, axis)
        max_a = getattr(bmax, axis)

        if abs(d_a) < 1e-12:
            if o_a < min_a or o_a > max_a:
                return False
            continue

        inv_d = 1.0 / d_a
        t0 = (min_a - o_a) * inv_d
        t1 = (max_a - o_a) * inv_d
        if t0 > t1:
            t0, t1 = t1, t0

        t_min = max(t_min, t0)
        t_max = min(t_max, t1)
        if t_max < t_min:
            return False

    return True


class Cell:

    def generate_planes(self):
        mid = (self.min + self.max) / 2.0
        self.planes.append(Plane( glm.vec3(self.min.x, mid.y, mid.z), glm.vec3(1.0,0.0,0.0),BasicMaterial(color=[1.0,1.0,1.0])))
        self.planes.append(Plane(glm.vec3(self.max.x, mid.y, mid.z),glm.vec3(-1.0,0.0,0.0),  BasicMaterial(color=[1.0,1.0,1.0])))
        self.planes.append(Plane(glm.vec3(mid.x, mid.y, self.min.z),glm.vec3(0.0,1.0,0.0),  BasicMaterial(color=[1.0,1.0,1.0])))
        self.planes.append(Plane(glm.vec3(mid.x, mid.y, mid.z),glm.vec3(0.0,-1.0,0.0),  BasicMaterial(color=[1.0,1.0,1.0])))
        self.planes.append(Plane(glm.vec3(mid.x, mid.y, self.min.z),glm.vec3(0.0,0.0,1.0),  BasicMaterial(color=[1.0,1.0,1.0])))
        self.planes.append(Plane(glm.vec3(mid.x, mid.y, self.max.z),glm.vec3(0.0,0.0,-1.0),  BasicMaterial(color=[1.0,1.0,1.0])))
        
    def __init__(self, min, max):
        self.min = min
        self.max = max
        self.triangles = []
        self.planes = []
        self.children = []
        self.generate_planes()
    
    def hit(self, ray, t_min, t_max):
        if not ray_hit_aabb(ray, self.min, self.max, t_min, t_max):
            return None, None

        best_t = t_max
        best_tri = None

        # tester les triangles
        if len(self.children) == 0:
            for tri in self.triangles:
                t = tri.hit(ray, t_min, best_t)
            
                if t is not None and t >= t_min and t <= best_t:
                    best_t = t
                    best_tri = tri
            return (best_t, best_tri) if best_tri is not None else (None, None)

        
        for child in self.children:
            t, tri = child.hit(ray, t_min, best_t)  
            if tri is not None and t < best_t:
                best_t = t
                best_tri = tri

        return (best_t, best_tri) if best_tri is not None else (None, None)


class Octree(Object):
    model = None
    min = glm.vec3(0.0,0.0,0.0)
    max = glm.vec3(0.0,0.0,0.0)
    num_cells = 0
    max_depth = 20
    root = None

    planes = []
    
    def compute_boundingBox(self):
        min = glm.vec3(sys.float_info.max, sys.float_info.max, sys.float_info.max)
        max = glm.vec3(-sys.float_info.max, -sys.float_info.max, -sys.float_info.max)
        for v in self.model.vertices:
            if v.x < min.x:
                min.x = v.x
            if v.y < min.y:
                min.y = v.y
            if v.z < min.z:
                min.z = v.z
            if v.x > max.x:
                max.x = v.x
            if v.y > max.y:
                max.y = v.y
            if v.z > max.z:
                max.z = v.z
        self.min = min
        self.max = max

    def __init__(self, model, mat=None):
        self.model = model
        self.compute_boundingBox()
        self.root = Cell(self.min, self.max)
        self.num_cells = 1
        self.root.triangles = self.model.triangles
        for t in self.root.triangles:
            t.parent = self
    
    def isInCell(self, triangle, cell):
        eps = 1e-12
        for v in triangle.vertices:
            if (v.x >= cell.min.x - eps and v.x <= cell.max.x + eps and
                v.y >= cell.min.y - eps and v.y <= cell.max.y + eps and
                v.z >= cell.min.z - eps and v.z <= cell.max.z + eps):
                return True
        return False

    def subdivide_cell(self, cell, depth):
        if depth >= self.max_depth or len(cell.triangles) <= 100:
            return
        mid = (cell.min + cell.max) / 2
        cell.children = []
        cell.children.append(Cell(cell.min, mid))
        cell.children.append(Cell(glm.vec3(mid.x, cell.min.y, cell.min.z), glm.vec3(cell.max.x, mid.y, mid.z)))
        cell.children.append(Cell(glm.vec3(mid.x, cell.min.y, mid.z), glm.vec3(cell.max.x, mid.y, cell.max.z)))
        cell.children.append(Cell(glm.vec3(cell.min.x, cell.min.y, mid.z), glm.vec3(mid.x, mid.y, cell.max.z)))
        
        cell.children.append(Cell(glm.vec3(cell.min.x, mid.y, cell.min.z), glm.vec3(mid.x, cell.max.y, mid.z)))
        cell.children.append(Cell(glm.vec3(mid.x, mid.y, cell.min.z), glm.vec3(cell.max.x, cell.max.y, mid.z)))
        cell.children.append(Cell(glm.vec3(mid.x, mid.y, mid.z), glm.vec3(cell.max.x, cell.max.y, cell.max.z)))
        cell.children.append(Cell(glm.vec3(cell.min.x, mid.y, mid.z), glm.vec3(mid.x, cell.max.y, cell.max.z)))
        
        for triangle in list(cell.triangles):
            for c in cell.children:
                if self.isInCell(triangle, c):
                    c.triangles.append(triangle)
        cell.triangles = []
        for c in cell.children:
            self.subdivide_cell(c, depth +1)
    
    
    def generate_octree(self):
        self.subdivide_cell(self.root, 0)

    def hit(self, ray, t_min, t_max):
        t, tri = self.root.hit(ray, t_min, t_max)
        self.last_hit_triangle = tri
        self.last_hit_ray = ray
        return t


    def getNormal(self, hitPoint):
        tri = getattr(self, "last_hit_triangle", None)
        if tri is None:
            return glm.vec3(0.0, 1.0, 0.0) 
        return tri.getNormal(hitPoint)

    def getColor(self, hitPoint):
        tri = getattr(self, "last_hit_triangle", None)
        if tri is None:
            return glm.vec3(1.0, 1.0, 1.0)  
        return glm.vec3(1.0, 1.0, 1.0)
