
from pyglm import glm
import numpy as np
from PIL import Image
from ray import Ray
import math 


class Camera():
    fov_y = 1
    screen_height = 556
    screen_width = 556
    position = [0,0,0]
    up_vector = [0,1,0]
    eye_to_world_matrix = glm.mat4x4()

    def __init__(self, fov_y, screen_height, screen_width, position, target) -> None:
        self.position = position
        self.fov_y = glm.radians(fov_y)
        self.screen_height = screen_height
        self.screen_width = screen_width
        view_matrix = glm.lookAt(position, target, self.up_vector)
        self.eye_to_world_matrix = glm.inverse(view_matrix)
       

    def generateRay(self, x_pixel, y_pixel) -> Ray:
        origin = self.position

        x_norm = ((x_pixel + 0.5) / self.screen_width) * 2.0 - 1.0
        y_norm = 1 - ( (y_pixel + 0.5) / self.screen_height * 2.0 )
        aspect_ratio = self.screen_width / self.screen_height
        half_height = math.tan(self.fov_y / 2.0)
        x_camera = x_norm * aspect_ratio * half_height
        y_camera = y_norm * half_height
        z_camera = -1.0 
        
        # Point P sur le viewport en espace camera 
        p_camera = glm.vec4(x_camera, y_camera, z_camera, 1.0)
        
        # 4. Transformer ce point en espace monde 
        p_world_homogenous = self.eye_to_world_matrix * p_camera
        
        # Division par W pour obtenir les coordonnÃ©es 3D
        p_world = glm.vec3(p_world_homogenous) / p_world_homogenous.w

        # La direction est le vecteur allant de l'origine (caméra) au point P
        direction = p_world - origin
        
        # 6. Retourner le rayon normalisé 
        return Ray(origin, direction)
    
    def generateRay_Anti_Aliasing(self, x_pixel, y_pixel, dx, dy) -> Ray:
        origin = self.position

        # dx, dy dans [0,1) => échantillonnage dans le pixel
        x_norm = ((x_pixel + dx) / self.screen_width) * 2.0 - 1.0
        y_norm = 1.0 - ((y_pixel + dy) / self.screen_height) * 2.0

        aspect_ratio = self.screen_width / self.screen_height
        half_height = math.tan(self.fov_y / 2.0)

        x_camera = x_norm * aspect_ratio * half_height
        y_camera = y_norm * half_height
        z_camera = -1.0

        p_camera = glm.vec4(x_camera, y_camera, z_camera, 1.0)
        p_world_homogenous = self.eye_to_world_matrix * p_camera
        p_world = glm.vec3(p_world_homogenous) / p_world_homogenous.w

        direction = p_world - origin
        return Ray(origin, direction)


    def render_image(self):
        image = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.float32)
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                ray = self.generateRay(x, y)
                direction = ray.direction
                
                couleur = (direction + glm.vec3(1.0, 1.0, 1.0)) * 0.7
                
                # Stocker avec les indices numériques
                image[y, x, 0] = couleur[0]  # R
                image[y, x, 1] = couleur[1]  # G
                image[y, x, 2] = couleur[2]  # B
        
        return image