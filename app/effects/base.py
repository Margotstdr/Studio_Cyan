from dataclasses import dataclass

@dataclass
class Param:
    nom: str
    minimum: float
    maximum: float
    defaut: float


class Effet:
    nom = ""
    params = []

    def appliquer(self, image, valeurs):
        raise NotImplementedError
