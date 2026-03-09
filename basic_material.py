from pyglm import glm

class BasicMaterial:
    def __init__(self, color=None):
        if color is None:
            self.color = glm.vec3(1.0, 1.0, 1.0)
        else:
            self.color = glm.vec3(color[0], color[1], color[2])

    def shade(self, hit_point, normal, base_color, light_pos, view_dir, scene):
        # Lambert simple
        L = glm.normalize(light_pos - hit_point)
        cos_theta = glm.dot(L, normal)
        if cos_theta < 0.0:
            cos_theta = 0.0
        direct = base_color * cos_theta
        return direct
