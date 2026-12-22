from PIL import Image

from app.effects.cyanotype import Cyanotype


def appliquer(couleur, intensite):
    image = Image.new("RGB", (1, 1), couleur)
    valeurs = {"intensite": intensite, "contraste": 1, "grain": 0, "lumiere": 1.2}
    return Cyanotype().appliquer(image, valeurs).getpixel((0, 0))


def test_noir():
    assert appliquer((0, 0, 0), 1) == (7, 38, 91)


def test_blanc():
    assert appliquer((255, 255, 255), 1) == (183, 206, 237)


def test_intensite_zero():
    assert appliquer((255, 0, 0), 0) == (255, 0, 0)