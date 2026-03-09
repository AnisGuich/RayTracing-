from abc import ABC, abstractmethod

class Object(ABC):

    @abstractmethod
    def hit(self, ray):
        pass

    @abstractmethod
    def getColor(self, hitPoint):
        pass

    @abstractmethod
    def getNormal(self, hitPoint):
        pass
