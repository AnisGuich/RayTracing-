# Fichier ray.py

from pyglm import glm

class Ray:
    """Représente un rayon (demi-droite) O + tD."""
    
    def __init__(self, origin: glm.vec3, direction: glm.vec3):
        """
        Constructeur (Point b)
        :param origin: Point d'origine O du rayon (glm.vec3)
        :param direction: Vecteur de direction D du rayon (glm.vec3)
        """
        self.origin = origin
        # Normalisation de la direction 
        self.direction = glm.normalize(direction)

    def point_at_parameter(self, t: float) -> glm.vec3:
        return self.origin + self.direction * t