from pyglm import glm
from ray import Ray
from sphere import Sphere

class Scene:
    def __init__(self):
        self.objects = []

    def add_object(self, obj):
        self.objects.append(obj)

    def hit(self, ray, t_min, t_max):
        closest_t = t_max
        closest_object = None

        for obj in self.objects:
            t = obj.hit(ray, t_min, closest_t)
            if t is not None:
                closest_t = t
                closest_object = obj

        if closest_object is not None:
            return closest_t, closest_object
        else:
            return None, None

    def is_in_shadow(self, point, light_pos):
        to_light = light_pos - point
        dist_light = glm.length(to_light)
        to_light_dir = glm.normalize(to_light)
        
        # Décalage pour éviter l'auto-ombre ( une solution proposé par l'IA)
        eps = 1e-3
        shadow_ray = Ray(point + to_light_dir * eps, to_light_dir)

        _,obj_shadow = self.hit(shadow_ray, 0.001, dist_light)
        return obj_shadow is not None

    def phong_shading(self, hit_point, normal, base_color, light_pos, view_pos, k_a, k_d, k_s, shininess):
       
        ambient = k_a * base_color

        if self.is_in_shadow(hit_point, light_pos):
            return ambient

        L = glm.normalize(light_pos - hit_point)
        V = glm.normalize(view_pos - hit_point)

        diff = max(0.0, glm.dot(normal, L))
        diffuse = k_d * diff * base_color

        R = glm.reflect(-L, normal) 
        rv = max(0.0, glm.dot(R, V))
        spec_factor = pow(rv, shininess)
        specular = k_s * spec_factor * glm.vec3(1.0, 1.0, 1.0)

        return ambient + diffuse + specular



'''  
    def shade_tp3_q2(self, ray, light_pos):
        t, obj = self.hit(ray, 0.001, 1000.0)
        if obj is None:
            return glm.vec3(0.0, 0.0, 0.0)

        hit_point = ray.origin + t * ray.direction
        normal = glm.normalize(obj.getNormal(hit_point))
        base_color = obj.getColor(hit_point)

        # --- CALCUL Ã‰CLAIRAGE + OMBRES ---
        L = glm.normalize(light_pos - hit_point)
        cos_theta = max(0.0, glm.dot(L, normal))
        
        # Te
        direct = base_color * cos_theta

        if not isinstance(obj, Sphere) or obj.ior <= 0.0:
            return direct

        # --- RÃ‰FRACTION ENTRÃ‰E ---
        n_air, n_obj = 1.0, obj.ior
        I = glm.normalize(ray.direction)
        cos_i = glm.dot(I, normal)
        
        eta = n_air / n_obj if cos_i < 0.0 else n_obj / n_air
        N = normal if cos_i < 0.0 else -normal
        p_in = hit_point - N * 1e-4 # DÃ©calage vers l'intÃ©rieur

        T_in = glm.refract(I, N, eta)
        if glm.length(T_in) == 0.0: return direct

        ray_in = Ray(p_in, T_in)

        # --- INTERSECTION Ã€ L'INTÃ‰RIEUR (Correction majeure) ---
        # On cherche n'importe quoi Ã  l'intÃ©rieur, pas juste la sortie
        t_inter, obj_inter = self.hit(ray_in, 0.001, 1000.0)
        
        if obj_inter is None: return direct

        # Si on touche la petite sphÃ¨re blanche interne
        if obj_inter != obj:
            # On colore l'objet interne (Lambert simple)
            p_internal = ray_in.origin + t_inter * ray_in.direction
            n_internal = obj_inter.getNormal(p_internal)
            l_internal = glm.normalize(light_pos - p_internal)
            return obj_inter.getColor(p_internal) * max(0.0, glm.dot(l_internal, n_internal))

        # --- RÃ‰FRACTION SORTIE (si on a touchÃ© la face arriÃ¨re de la sphÃ¨re de verre) ---
        p_exit = ray_in.origin + t_inter * ray_in.direction
        n_exit = glm.normalize(obj_inter.getNormal(p_exit))
        
        I2 = glm.normalize(ray_in.direction)
        eta2 = n_obj / n_air
        cos2 = glm.dot(I2, n_exit)
        N2 = n_exit if cos2 < 0.0 else -n_exit

        T_out = glm.refract(I2, N2, eta2)
        if glm.length(T_out) == 0.0: return direct

        p_out = p_exit + n_exit * 1e-3 # Sortie vers l'air
        ray_out = Ray(p_out, T_out)

        # Rendu du fond Ã  travers le verre
        t3, obj3 = self.hit(ray_out, 0.001, 1000.0)
        if obj3 is None: return glm.vec3(0.0)

        p3 = ray_out.origin + t3 * ray_out.direction
        n3 = obj3.getNormal(p3)
        l3 = glm.normalize(light_pos - p3)
            
        return obj3.getColor(p3) * max(0.0, glm.dot(l3, n3))


    def shade_tp3_q1(self, ray, light_pos):
        # 1) Rayon camÃ©ra -> scÃ¨ne
        t, obj = self.hit(ray, 0.001, 1000.0)
        if obj is None:
            return glm.vec3(0.0, 0.0, 0.0)

        hit_point = ray.origin + t * ray.direction
        normal = obj.getNormal(hit_point)

        # Lambert classique (TP2) = couleur locale
        DL = light_pos - hit_point
        DL = glm.normalize(DL)
        cos_theta = glm.dot(DL, normal)
        if cos_theta < 0.0:
            cos_theta = 0.0
        base_color = obj.getColor(hit_point)
        direct = base_color * cos_theta

        # Si ce n'est pas la sphÃ¨re -> juste Lambert
        if not isinstance(obj, Sphere):
            return direct

        # 2) RÃ©flexion avec glm.reflect (un seul rebond)
        dir_in = glm.normalize(ray.direction)
        refl_dir = glm.reflect(dir_in, normal)

        # petit dÃ©calage pour Ã©viter l'auto-intersection
        eps = 1e-3
        refl_origin = hit_point + normal * eps
        refl_ray = Ray(refl_origin, refl_dir)

        # 3) Un seul rebond rÃ©flÃ©chi pour aller chercher un mur / sol
        t_r, obj_r = self.hit(refl_ray, 0.001, 1000.0)
        if obj_r is None:
            return direct  # rien derriÃ¨re, on garde la couleur locale

        hit_point_r = refl_ray.origin + t_r * refl_ray.direction
        normal_r = obj_r.getNormal(hit_point_r)

        DL_r = light_pos - hit_point_r
        DL_r = glm.normalize(DL_r)
        cos_theta_r = glm.dot(DL_r, normal_r)
        if cos_theta_r < 0.0:
            cos_theta_r = 0.0

        base_color_r = obj_r.getColor(hit_point_r)
        reflected_color = base_color_r * cos_theta_r

        # 4) Q1 : la sphÃ¨re montre ce qu'elle voit en rÃ©flexion
        return reflected_color
        # ou, si tu veux un peu de sa couleur locale :
        # return 0.2 * direct + 0.8 * reflected_color


    def shade_tp3_q3(self, ray, light_pos):
 
        t, obj = self.hit(ray, 0.001, 1000.0)
        if obj is None: return glm.vec3(0.0)

        hit_point = ray.origin + t * ray.direction
        normal = glm.normalize(obj.getNormal(hit_point))
        base_color = obj.getColor(hit_point)

        L = glm.normalize(light_pos - hit_point)
        cos_theta = max(0.0, glm.dot(L, normal))

        direct = base_color * cos_theta # Zone Ã©clairÃ©e
        if cos_theta < 0.0:
            cos_theta = 0.0

        direct = base_color * cos_theta

        # 1) Plans : juste Lambert + ombre
        if not isinstance(obj, Sphere):
            return direct

        # 2) SphÃ¨res diffuses (droite + petite interne) : ior == 0.0
        if obj.ior == 0.0:
            return direct

        # 3) SphÃ¨re miroir (gauche) : ior < 0.0 -> rÃ©flexion pure (Q1)
        if obj.ior < 0.0:
            return self.shade_tp3_q1(ray, light_pos)
        
        # 2) SphÃ¨res diffuses : ior == 0.0
        if obj.ior == 0.0:
            return direct

        # 3) SphÃ¨re miroir : ior < 0.0 -> rÃ©flexion pure (Q1)
        if obj.ior < 0.0:
            return self.shade_tp3_q1(ray, light_pos)

        # 4) Grande sphÃ¨re de verre (ior > 0.0) : Fresnel + rÃ©fraction
        n_air = 1.0
        n_obj = obj.ior
        I = glm.normalize(ray.direction)



        # cos(Î¸) entre -I (vers la camÃ©ra) et N
        cos_theta_view = glm.dot(-I, normal)
        if cos_theta_view < 0.0:
            cos_theta_view = 0.0

        R0 = ((n_air - n_obj) / (n_air + n_obj))**2
        R = R0 + (1.0 - R0) * (1.0 - cos_theta_view)**5

        # Couleur rÃ©flexion / rÃ©fraction
        color_reflection = self.shade_tp3_q1(ray, light_pos)
        color_refraction = self.shade_tp3_q2(ray, light_pos)

        return direct + R * color_reflection + (1.0 - R) * color_refraction
'''


'''  
    def shade_tp3_q3(self, ray, light_pos):
        # 1) intersection camÃ©ra -> scÃ¨ne (comme dans Q1/Q2)
        t, obj = self.hit(ray, 0.001, 1000.0)
        if obj is None:
            return glm.vec3(0.0, 0.0, 0.0)

        hit_point = ray.origin + t * ray.direction
        normal = glm.normalize(obj.getNormal(hit_point))

        # Si ce n'est pas la sphÃ¨re : on garde le shading Q2 (Lambert)
        if not isinstance(obj, Sphere):
            # exactement le mÃªme Lambert que dans shade_tp3_q2
            base_color = obj.getColor(hit_point)
            L = glm.normalize(light_pos - hit_point)
            cos_theta = glm.dot(L, normal)
            if cos_theta < 0.0:
                cos_theta = 0.0
            return base_color * cos_theta

        # 2) Coefficient de Fresnel (mÃ©thode du cours/TP)
        n_air = 1.0
        n_obj = obj.ior

        I = glm.normalize(ray.direction)
        # cos(Î¸) entre -I (vers la camÃ©ra) et N comme en cours
        cos_theta_view = glm.dot(-I, normal)
        if cos_theta_view < 0.0:
            cos_theta_view = 0.0

        R0 = ((n_air - n_obj) / (n_air + n_obj))**2
        R = R0 + (1.0 - R0) * (1.0 - cos_theta_view)**5

        # 3) Couleur rÃ©flexion = rÃ©sultat de la mÃ©thode Q1
        color_reflection = self.shade_tp3_q1(ray, light_pos)

        # 4) Couleur rÃ©fraction = rÃ©sultat de la mÃ©thode Q2
        color_refraction = self.shade_tp3_q2(ray, light_pos)

        # 5) Combinaison Fresnel (TP : R * refl + (1-R) * refr)
        return R * color_reflection + (1.0 - R) * color_refraction

    def shade_tp3_q1(self, ray, light_pos):
        # 1) Rayon camÃ©ra -> scÃ¨ne
        t, obj = self.hit(ray, 0.001, 1000.0)
        if obj is None:
            return glm.vec3(0.0, 0.0, 0.0)

        hit_point = ray.origin + t * ray.direction
        normal = obj.getNormal(hit_point)

        # Lambert classique (TP2) = couleur locale
        DL = light_pos - hit_point
        DL = glm.normalize(DL)
        cos_theta = glm.dot(DL, normal)
        if cos_theta < 0.0:
            cos_theta = 0.0
        base_color = obj.getColor(hit_point)
        direct = base_color * cos_theta

        # Si ce n'est pas la sphÃ¨re -> juste Lambert
        if not isinstance(obj, Sphere):
            return direct

        # 2) RÃ©flexion avec glm.reflect (un seul rebond)
        dir_in = glm.normalize(ray.direction)
        refl_dir = glm.reflect(dir_in, normal)

        # petit dÃ©calage pour Ã©viter l'auto-intersection
        eps = 1e-3
        refl_origin = hit_point + normal * eps
        refl_ray = Ray(refl_origin, refl_dir)

        # 3) Un seul rebond rÃ©flÃ©chi pour aller chercher un mur / sol
        t_r, obj_r = self.hit(refl_ray, 0.001, 1000.0)
        if obj_r is None:
            return direct  # rien derriÃ¨re, on garde la couleur locale

        hit_point_r = refl_ray.origin + t_r * refl_ray.direction
        normal_r = obj_r.getNormal(hit_point_r)

        DL_r = light_pos - hit_point_r
        DL_r = glm.normalize(DL_r)
        cos_theta_r = glm.dot(DL_r, normal_r)
        if cos_theta_r < 0.0:
            cos_theta_r = 0.0

        base_color_r = obj_r.getColor(hit_point_r)
        reflected_color = base_color_r * cos_theta_r

        # 4) Q1 : la sphÃ¨re montre ce qu'elle voit en rÃ©flexion
        return reflected_color
        # ou, si tu veux un peu de sa couleur locale :
        # return 0.2 * direct + 0.8 * reflected_color



    def shade_tp3_q2(self, ray, light_pos):
        # 1) rayon camÃ©ra -> scÃ¨ne
        t, obj = self.hit(ray, 0.001, 1000.0)
        if obj is None:
            return glm.vec3(0.0, 0.0, 0.0)

        hit_point = ray.origin + t * ray.direction
        normal = glm.normalize(obj.getNormal(hit_point))
        base_color = obj.getColor(hit_point)

        # Lambert local (TP2)
        L = glm.normalize(light_pos - hit_point)
        cos_theta = glm.dot(L, normal)
        if cos_theta < 0.0:
            cos_theta = 0.0
        direct = base_color * cos_theta

        # Si ce n'est pas la sphÃ¨re : Lambert
        if not isinstance(obj, Sphere):
            return direct

        # --- 2) RÃ©fraction Ã  l'ENTRÃ‰E : air -> objet ---
        n_air = 1.0
        n_obj = obj.ior

        I = glm.normalize(ray.direction)
        cos_i = glm.dot(I, normal)

        # cas standard camÃ©ra: on entre, donc cos_i < 0
        if cos_i < 0.0:
            eta = n_air / n_obj
            N = normal
            # dÃ©calage "sur la normale" vers l'intÃ©rieur
            p_in = hit_point - normal * 1e-3
        else:
            # au cas oÃ¹ (si on dÃ©marre dans la sphÃ¨re)
            eta = n_obj / n_air
            N = -normal
            p_in = hit_point + normal * 1e-3

        T_in = glm.refract(I, N, eta)
        if glm.length(T_in) == 0.0:
            return direct  # rÃ©flexion totale interne (on ne gÃ¨re pas en Q2)

        ray_in = Ray(p_in, T_in)

        # --- 3) Intersection de sortie : on doit retoucher la sphÃ¨re ---
        t_exit = obj.hit(ray_in, 0.001, 1000.0)
        if t_exit is None:
            return direct

        p_exit = ray_in.origin + t_exit * ray_in.direction
        n_exit = glm.normalize(obj.getNormal(p_exit))  # normale gÃ©omÃ©trique (vers l'extÃ©rieur)

        # --- 4) RÃ©fraction Ã  la SORTIE : objet -> air (ratio inversÃ©) ---
        I2 = glm.normalize(ray_in.direction)
        eta2 = n_obj / n_air

        # on sort: la normale pour refract doit Ãªtre orientÃ©e "contre" le rayon incident
        # ici dot(I2, n_exit) est en gÃ©nÃ©ral > 0, donc on prend -n_exit
        cos2 = glm.dot(I2, n_exit)
        N2 = n_exit if cos2 < 0.0 else -n_exit


        T_out = glm.refract(I2, N2, eta2)
        if glm.length(T_out) == 0.0:
            return direct

        # dÃ©calage "sur la normale" vers l'extÃ©rieur
        p_out = p_exit + n_exit * 1e-2
        ray_out = Ray(p_out, T_out)

        # --- 5) Ce que voit le rayon en dehors de la sphÃ¨re (mur/sol) ---
        
        t3, obj3 = self.hit(ray_out, 0.001, 1000.0)
        if obj3 is None:
            return glm.vec3(0.0, 0.0, 0.0)

        p3 = ray_out.origin + t3 * ray_out.direction
        n3 = glm.normalize(obj3.getNormal(p3))
        c3 = obj3.getColor(p3)

        L3 = glm.normalize(light_pos - p3)
        cos3 = glm.dot(L3, n3)
        if cos3 < 0.0:
            cos3 = 0.0

        return c3 * cos3
'''


