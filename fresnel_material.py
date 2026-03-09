from pyglm import glm
from ray import Ray
import math

class FresnelMaterial:
    def __init__(self, ior=1.5):
        self.ior = ior

    def _get_color_from_ray(self, scene, ray, light_pos, depth=0):
        #   Limite de profondeur pour éviter récursion infinie
        if depth > 3:
            return glm.vec3(0.0) 

        # Lancer le rayon dans la scène
        hit_data = scene.hit(ray, 0.001, 1000.0)
        t = hit_data[0]
        obj = hit_data[1]

        if obj is None:
            return glm.vec3(0.0) 

        hit_point = ray.origin + t * ray.direction
        normal = obj.getNormal(hit_point)
        
        # Récupérer la couleur de l'objet touché
        if hasattr(obj, "getColor"):
             base_color = obj.getColor(hit_point)
        else:
             base_color = glm.vec3(1.0)

        L = glm.normalize(light_pos - hit_point)
        N_obj = glm.normalize(normal)
        
        # Ombre portée
        shadow_factor = 1.0
        if scene.is_in_shadow(hit_point, light_pos):
            shadow_factor = 0.2 

        direct = max(0.0, glm.dot(N_obj, L))
        
        # On retourne la couleur éclairée
        return base_color * (direct * shadow_factor + 0.1) 

    def shade(self, hit_point, normal, base_color, light_pos, view_dir, scene, obj):
        
        I = glm.normalize(view_dir) 
        N = glm.normalize(normal)
        
        eta_i = 1.0      
        eta_t = self.ior 
        
        cos_i = glm.dot(I, N)
        
        if cos_i > 0:
            N = -N 
            eta_i = self.ior
            eta_t = 1.0
        else:
            cos_i = -cos_i

        eta = eta_i / eta_t
        r0 = ((eta_i - eta_t) / (eta_i + eta_t)) ** 2
        
       
        R = r0 + (1.0 - r0) * math.pow(1.0 - cos_i, 5)
        
        if eta_i > eta_t:
            sin2_t = (eta ** 2) * (1.0 - cos_i ** 2)
            if sin2_t > 1.0:
                R = 1.0 

        R = max(0.0, min(1.0, R)) 

       
        bias = 0.001
        final_color = glm.vec3(0.0)

       
        if R > 0.0:
            refl_dir = glm.reflect(I, N) 
            refl_ray = Ray(hit_point + N * bias, glm.normalize(refl_dir))
            c_refl = self._get_color_from_ray(scene, refl_ray, light_pos, depth=1)
            final_color += c_refl * R

        
        if R < 1.0:
            refr_dir = glm.refract(I, N, eta)
            if glm.length(refr_dir) > 0.0:
                refr_ray = Ray(hit_point - N * bias, glm.normalize(refr_dir))
                c_refr = self._get_color_from_ray(scene, refr_ray, light_pos, depth=1)
                final_color += c_refr * (1.0 - R)

        return final_color
