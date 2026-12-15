"""Descarrega el GTFS estàtic de Renfe Cercanías/Rodalies (horaris programats).

Serveix per saber a quina línia (route) pertany cada trip_id del temps real
i quina era l'hora prevista. Renfe només publica unes setmanes d'horaris,
per això el desem cada setmana.
"""
import io
import os
import zipfile
from datetime import datetime, timezone

import requests

URL = "https://ssl.renfe.com/ftransit/Fichero_CER_FOMENTO/fomento_transit.zip"

ara = datetime.now(timezone.utc)
r = requests.get(URL, timeout=120)
r.raise_for_status()

carpeta = "data/gtfs_estatic"
os.makedirs(carpeta, exist_ok=True)
with open(f"{carpeta}/{ara:%Y-%m-%d}.zip", "wb") as f:
    f.write(r.content)
print(f"OK GTFS estàtic: {len(r.content)} bytes")

# Pista ràpida al registre: quines línies hi ha de Girona / RG1 / R11
z = zipfile.ZipFile(io.BytesIO(r.content))
nom_routes = [n for n in z.namelist() if n.endswith("routes.txt")][0]
for linia in io.TextIOWrapper(z.open(nom_routes), encoding="utf-8-sig"):
    if any(k in linia.upper() for k in ("RG1", "R11", "GIRONA", "PORTBOU", "FIGUERES")):
        print("ROUTE:", linia.strip())
