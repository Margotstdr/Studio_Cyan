import numpy as np
from PIL import Image, ImageFilter, ImageOps
from app.effects.base import Effet, Param


def vers_lineaire(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def vers_srgb(l):
    return np.where(l <= 0.0031308, 12.92 * l, 1.055 * l ** (1 / 2.4) - 0.055)


class Cyanotype(Effet):
    nom = "Cyanotype"
    params = [
        Param("intensite", 0, 1, 1),
        Param("contraste", 0.5, 2, 1),
        Param("grain", 0, 1, 0.08),
        Param("lumiere", 0.5, 2, 1.2),
    ]

    def appliquer(self, image, valeurs):
        image = ImageOps.exif_transpose(image).convert("RGB")
        lineaire = vers_lineaire(np.array(image, dtype=np.float32) / 255)

        # Léger flou, proportionnel à la taille de la photo
        floue = image.filter(ImageFilter.GaussianBlur(max(image.size) / 1000))
        pixels = vers_lineaire(np.array(floue, dtype=np.float32) / 255)
        y = (0.2126 * pixels[:, :, 0]
             + 0.7152 * pixels[:, :, 1]
             + 0.0722 * pixels[:, :, 2])
        t = vers_srgb(y)

        # Niveaux automatiques
        bas, haut = np.percentile(t, [1, 99])
        if haut > bas:
            t = np.clip((t - bas) / (haut - bas), 0, 1)

        # Contraste, puis lumière
        t = np.clip((t - 0.5) * valeurs["contraste"] + 0.5, 0, 1)
        t = t ** (1 / valeurs["lumiere"])

        # Halo autour des zones claires
        clair = Image.fromarray((t * 255).astype(np.uint8))
        clair = clair.filter(ImageFilter.GaussianBlur(max(image.size) / 60))
        halo = np.array(clair, dtype=np.float32) / 255
        t = 1 - (1 - t) * (1 - 0.25 * halo ** 2)

        # Grain
        hasard = np.random.default_rng(7)
        t = np.clip(t + hasard.normal(0, 0.06, t.shape) * valeurs["grain"], 0, 1)

        # Rampe de couleurs, des ombres aux lumières
        positions = [0, 0.16, 0.36, 0.48, 0.61, 0.72, 0.81, 0.87, 0.92, 1]
        couleurs = np.array([
            [7, 38, 91],
            [7, 43, 100],
            [10, 59, 126],
            [10, 71, 143],
            [41, 97, 163],
            [99, 138, 189],
            [134, 168, 212],
            [160, 188, 229],
            [172, 198, 233],
            [183, 206, 237],
        ])
        degrade = np.zeros_like(lineaire)
        for canal in range(3):
            degrade[:, :, canal] = np.interp(t, positions, couleurs[:, canal])
        degrade = vers_lineaire(degrade / 255)

        intensite = valeurs["intensite"]
        resultat = (1 - intensite) * lineaire + intensite * degrade
        final = np.round(vers_srgb(resultat) * 255).astype(np.uint8)
        return Image.fromarray(final)