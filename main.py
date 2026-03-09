from image import save_image_to_file
import numpy as np
from pyglm import glm
from camera import Camera
from sphere import Sphere
from plan import Plane
from scene import Scene
import random
from obj_parser import parse_obj
from octree import Octree
from fresnel_material import FresnelMaterial  

'''###################################################
Une explication rapide de ma realisation de ce TP , durant les 3 premier TP j'avais deja implementer les fonctionnalitées de base
et les differents materiaux (lambert, blinn-phong) ainsi que la gestion des ombres et de l'anti-aliasing. mais sous forme de fonctions simples 
dans la classe scene. Pour le TP4 j'ai du refactorer mon code pour implementer les materiaux
sous forme de classes et faire en sorte que chaque objet ait associé a un materiau. c'est la ou j'ai eu le plus de mal 
car j'avais du mal a comprendre comment faire en sorte que chaque objet puisse utiliser son materiau
meme avec l'aide de l'IA et les commentaire dans les resources j'avais du mal a comprendre comment faire cela proprement.
je vais continuer a travailler dessus meme si je dois rendre ce TP avant que je puisse le faire proprement.
Merci pour votre comprehension.
vous trouverez ainsi toutes les images generées pour chaque question dans le dossier.
###################################################'''

aspect_ratio = 16.0/9.0
screen_width = 800
screen_height = 600

# Créer la caméra
cam = Camera(
    fov_y=90.0,
    screen_height=screen_height,
    screen_width=screen_width,
    position=glm.vec3(0, 0, 0),
    target=glm.vec3(0, 0, 1)
)

# Créer la scène
scene = Scene()
'''
# s : sphère de fond (Lambert)
s = Sphere(
    center = glm.vec3(0.0, 0.0, 4.0),
    radius = 1.0,
    color  = glm.vec3(1.0, 1.0, 1.0),
    ior    = 0.0          # Lambert
)
scene.add_object(s)

# s1 : sphère devant (indice 1.0)
s1 = Sphere(
    center = glm.vec3(0.0, 0.0, 2.0),
    radius = 1.0,
    color  = glm.vec3(1.0, 1.0, 1.0),
    ior    = 1.0
)
scene.add_object(s1)

# s2 : petite sphère verre à gauche
s2 = Sphere(
    center = glm.vec3(-2.0, 0.0, 2.0),
    radius = 0.5,
    color  = glm.vec3(0.5, 0.5, 0.5),
    ior    = 1.33
)
scene.add_object(s2)

# s3 : petite sphère miroir à droite
s3 = Sphere(
    center = glm.vec3(2.0, 0.0, 2.0),
    radius = 0.5,
    color  = glm.vec3(1.0, 1.0, 1.0),
    ior    = -1.0      # convention: < 0 -> miroir
)
scene.add_object(s3)

'''

# Plan droit (x = 5) - Rouge
scene.add_object(Plane(
    point=glm.vec3(5, 0, 0),
    normal=glm.vec3(-1, 0, 0),
    color=glm.vec3(1.0, 0.0, 0.0)
))

# Plan gauche (x = -5) - Bleu
scene.add_object(Plane(
    point=glm.vec3(-5, 0, 0),
    normal=glm.vec3(1, 0, 0),
    color=glm.vec3(0.0, 0.0, 1.0)
))

# Plan haut (y = 3) - Magenta
scene.add_object(Plane(
    point=glm.vec3(0, 3, 0),
    normal=glm.vec3(0, -1, 0),
    color=glm.vec3(1.0, 0.0, 1.0)
))

# Plan bas (y = -3) - Jaune
scene.add_object(Plane(
    point=glm.vec3(0, -3, 0),
    normal=glm.vec3(0, 1, 0),
    color=glm.vec3(1.0, 1.0, 0.0)
))

# Plan arrière (z = 5) - Cyan
scene.add_object(Plane(
    point=glm.vec3(0, 0, 5),
    normal=glm.vec3(0, 0, -1),
    color=glm.vec3(0.0, 1.0, 0.0)
))

# Plan avant (z = -5) - Noir
scene.add_object(Plane(
    point=glm.vec3(0, 0, -5),
    normal=glm.vec3(0, 0, 1),
    color=glm.vec3(0.0, 1.0, 1.0)
))

# 1. CHARGER le modèle
bunny = parse_obj("/Users/guichenitianis/TP_Rendu_GUICHENITI/bunny.obj")

center = bunny.barycentre()
bunny.translate(-center)
bunny.scale_uniform(8.0)
bunny.rotate_y(180)
bunny.translate(glm.vec3(0.0, -1.0, 3.0))
mat_glass = FresnelMaterial(ior=1.5)

bunny.generate_triangles() 

bunny_octree = Octree(bunny)
bunny_octree.generate_octree()

bunny_octree.material = mat_glass 
scene.add_object(bunny_octree)

'''
# Render l'image
image = np.zeros((screen_height, screen_width, 3), dtype=np.float32)

for y in range(screen_height):
    for x in range(screen_width):
        ray = cam.generateRay(x, y)
        
        # Tester l'intersection avec tous les objets de la scène
        t, obj = scene.hit(ray, 0.001, 1000.0)  # t_min = 0.001 pour éviter l'acné
        
        if obj is not None:
            # Intersection trouvée : afficher la couleur de l'objet
            color = obj.getColor(None)
            image[y, x, 0] = color[0]
            image[y, x, 1] = color[1]
            image[y, x, 2] = color[2]
        else:
            # Pas d'intersection : afficher du gris
            image[y, x, 0] = 0.5
            image[y, x, 1] = 0.5
            image[y, x, 2] = 0.5

'''
###################################################
##### Question TP2 : Rendu avec anti-aliasing + éclairage #####
###################################################
'''
SAMPLES_PER_PIXEL = 16
image = np.zeros((screen_height, screen_width, 3), dtype=np.float32)

light_pos = glm.vec3(0.0, 2.0, 2.0)

for y in range(screen_height):
    for x in range(screen_width):

        col = glm.vec3(0.0, 0.0, 0.0)

        for s in range(SAMPLES_PER_PIXEL):
            dx = random.random()  # dans [0,1)
            dy = random.random()  # dans [0,1)

            ray = cam.generateRay_Anti_Aliasing(x, y, dx, dy)
            t, obj = scene.hit(ray, 0.001, 1000.0)

            if obj is not None:
                hit_point = ray.origin + t * ray.direction
                normal = obj.getNormal(hit_point)
                DL = light_pos - hit_point
                DL = glm.normalize(DL)
                cos_theta = glm.dot(DL, normal)
                if cos_theta < 0.0:
                    cos_theta = 0.0
                base_color = obj.getColor(hit_point)
                shaded_color = base_color * cos_theta
                col += shaded_color
            else:
                col += glm.vec3(0.0, 0.0, 0.0)

        col /= float(SAMPLES_PER_PIXEL)

        image[y, x, 0] = col[0]
        image[y, x, 1] = col[1]
        image[y, x, 2] = col[2]

save_image_to_file(None, image, "tp2_q2_lumiere.png")
print("Image tp2_q2_lumiere.png générée !")
'''

##################################################
######## Question-3 TP2 : Rendu avec anti-aliasing + ombres #####
##################################################
'''
SAMPLES_PER_PIXEL = 16
image = np.zeros((screen_height, screen_width, 3), dtype=np.float32)

light_pos = glm.vec3(0.0, 2.0, 2.0)

for y in range(screen_height):
    for x in range(screen_width):

        col = glm.vec3(0.0, 0.0, 0.0)

        for s in range(SAMPLES_PER_PIXEL):
            dx = random.random()
            dy = random.random()

            ray = cam.generateRay_Anti_Aliasing(x, y, dx, dy)
            t, obj = scene.hit(ray, 0.001, 1000.0)

            if obj is not None:
                hit_point = ray.origin + t * ray.direction
                normal = obj.getNormal(hit_point)

                # ✅ test d'ombre via la scène
                if scene.is_in_shadow(hit_point, light_pos):
                    # dans l’ombre : pas de lumière
                    pass
                else:
                    # pas d'ombre : Lambert simple
                    to_light = light_pos - hit_point
                    to_light_dir = glm.normalize(to_light)
                    cos_theta = glm.dot(to_light_dir, normal)
                    if cos_theta < 0.0:
                        cos_theta = 0.0
                    base_color = obj.getColor(hit_point)
                    col += base_color * cos_theta
            else:
                # fond noir
                pass

        col /= float(SAMPLES_PER_PIXEL)

        image[y, x, 0] = col[0]
        image[y, x, 1] = col[1]
        image[y, x, 2] = col[2]


SAMPLES_PER_PIXEL = 16
image = np.zeros((screen_height, screen_width, 3), dtype=np.float32)

light_pos = glm.vec3(0.0, 2.0, 2.0)
view_pos = cam.position

k_a = 0.1    # ambiante
k_d = 1.0    # diffuse = même intensité que Lambert seul
k_s = 0.3    # spéculaire visible mais pas énorme
shininess = 16.0  # reflet pas trop serré


for y in range(screen_height):
    for x in range(screen_width):

        col = glm.vec3(0.0, 0.0, 0.0)

        for s in range(SAMPLES_PER_PIXEL):
            dx = random.random()
            dy = random.random()

            ray = cam.generateRay_Anti_Aliasing(x, y, dx, dy)
            t, obj = scene.hit(ray, 0.001, 1000.0)

            if obj is not None:
                hit_point = ray.origin + t * ray.direction
                normal = obj.getNormal(hit_point)
                base_color = obj.getColor(hit_point)

                shaded = scene.phong_shading(
                    hit_point, normal, base_color,
                    light_pos, view_pos,
                    k_a, k_d, k_s, shininess
                )
                col += shaded

        col /= float(SAMPLES_PER_PIXEL)

        image[y, x, 0] = col[0]
        image[y, x, 1] = col[1]
        image[y, x, 2] = col[2]

save_image_to_file(None, image, "tp2_q4_phong.png")
print("Image tp2_q4_phong.png générée !")
'''
###################################################
##### TP3 - Question 1 : Réflexion (un rebond) #####
###################################################
###################################################
##### TP3 - Question 1 : Réflexion #####
###################################################
'''
SAMPLES_PER_PIXEL = 16
image = np.zeros((screen_height, screen_width, 3), dtype=np.float32)
light_pos = glm.vec3(0.0, 2.0, 2.0)

for y in range(screen_height):
    for x in range(screen_width):
        col = glm.vec3(0.0, 0.0, 0.0)

        for s in range(SAMPLES_PER_PIXEL):
            dx = random.random()
            dy = random.random()

            ray = cam.generateRay_Anti_Aliasing(x, y, dx, dy)

            # toute la logique est dans Scene
            col += scene.shade_tp3_q1(ray, light_pos)


        col /= float(SAMPLES_PER_PIXEL)
        image[y, x, 0] = col[0]
        image[y, x, 1] = col[1]
        image[y, x, 2] = col[2]

save_image_to_file(None, image, "tp3_q1_reflexion.png")
print("Image tp3_q1_reflexion.png générée !")

'''
###################################################
##### TP3 - Question 2 : Réfraction #####
###################################################
'''
SAMPLES_PER_PIXEL = 16
image = np.zeros((screen_height, screen_width, 3), dtype=np.float32)
light_pos = glm.vec3(0.0, 2.0, 2.0)

for y in range(screen_height):
    for x in range(screen_width):
        col = glm.vec3(0.0, 0.0, 0.0)
        for s in range(SAMPLES_PER_PIXEL):
            dx = random.random()
            dy = random.random()
            ray = cam.generateRay_Anti_Aliasing(x, y, dx, dy)
            col += scene.shade_tp3(ray, light_pos)
        col /= float(SAMPLES_PER_PIXEL)
        image[y, x, 0] = col[0]
        image[y, x, 1] = col[1]
        image[y, x, 2] = col[2]

'''
SAMPLES_PER_PIXEL = 16  
image = np.zeros((screen_height, screen_width, 3), dtype=np.float32)
light_pos = glm.vec3(0.0, 0.80, 0.80) 
view_pos = cam.position
k_a = 0.1    
k_d = 1.0    
k_s = 0.3   
shininess = 16.0  


for y in range(screen_height):
    for x in range(screen_width):
        col = glm.vec3(0.0, 0.0, 0.0)

        for s in range(SAMPLES_PER_PIXEL):
            dx = random.random()
            dy = random.random()

            ray = cam.generateRay_Anti_Aliasing(x, y, dx, dy)
            
            t, obj = scene.hit(ray, 0.001, 1000.0)
            
            if obj is not None:
                hit_point = ray.origin + t * ray.direction
                normal = glm.normalize(obj.getNormal(hit_point))

                # Si c'est le lapin (Octree), on utilise le matériau du triangle touché
                if hasattr(obj, "last_hit_triangle") and obj.last_hit_triangle is not None:
                    tri = obj.last_hit_triangle
                    mat = getattr(tri, "mat", None)

                    if mat is not None and hasattr(mat, "shade"):
                        base_color = glm.vec3(1.0, 1.0, 1.0)
                        view_dir = glm.normalize(cam.position - hit_point)  
                        shaded = mat.shade(hit_point, normal, base_color, light_pos, view_dir, scene, tri)
                    else:
                        base_color = obj.getColor(hit_point)
                        shaded = scene.phong_shading(hit_point, normal, base_color,
                                                    light_pos, view_pos, k_a, k_d, k_s, shininess)
                else:
                    base_color = obj.getColor(hit_point)
                    shaded = scene.phong_shading(hit_point, normal, base_color,
                                                light_pos, view_pos, k_a, k_d, k_s, shininess)

                col += shaded

        col /= float(SAMPLES_PER_PIXEL)
        
        image[y, x, 0] = col[0]
        image[y, x, 1] = col[1]
        image[y, x, 2] = col[2]

save_image_to_file(None, image, "lapin_test.png")
print("Image lapin_test.png générée avec AA !")
