from pyglm import glm

class BlinnPhongMaterial:
    def __init__(self, ka=0.1, kd=1.0, ks=0.3, shininess=16.0):
        self.ka = ka
        self.kd = kd
        self.ks = ks
        self.shininess = shininess

    def shade(self, hit_point, normal, base_color, light_pos, view_dir, scene):
        # Ambiant
        ambient = self.ka * base_color

        # Diffus
        L = glm.normalize(light_pos - hit_point)
        diff = glm.dot(normal, L)
        if diff < 0.0:
            diff = 0.0
        diffuse = self.kd * diff * base_color

        # Blinn-Phong 
        V = glm.normalize(view_dir)
        H = glm.normalize(L + V)
        spec = glm.dot(normal, H)
        if spec < 0.0:
            spec = 0.0
        spec_factor = pow(spec, self.shininess)
        specular = self.ks * spec_factor * glm.vec3(1.0, 1.0, 1.0)

        return ambient + diffuse + specular
