from dataclasses import asdict

from fastapi import FastAPI, File, Form, HTTPException, Response, UploadFile
from PIL import Image

from app.effects.cyanotype import Cyanotype
import io
import json


app = FastAPI()

effets = {"cyanotype": Cyanotype()}


@app.get("/api/effects")
def liste_effets():
    return [
        {"id": cle, "nom": effet.nom, "params": [asdict(p) for p in effet.params]}
        for cle, effet in effets.items()
    ]


@app.post("/api/effects/{effet_id}")
def appliquer_effet(effet_id: str, photo: UploadFile = File(), valeurs: str = Form()):
    if effet_id not in effets:
        raise HTTPException(status_code=404, detail="Effet non trouvé")
    image = Image.open(photo.file)
    reglages = json.loads(valeurs)
    resultat = effets[effet_id].appliquer(image, reglages)
    tampon = io.BytesIO()
    resultat.save(tampon, format="PNG")
    return Response(tampon.getvalue(), media_type="image/png")