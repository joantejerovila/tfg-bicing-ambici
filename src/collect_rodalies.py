"""Descarrega els feeds GTFS-RT de Renfe i els desa tal com arriben (JSON comprimit).

Es desen TOTS els trens (no filtrem Girona) perquè encara no sabem quins
trip_id corresponen a la RG1 i l'R11. Hora del nom de fitxer: UTC.
"""
import gzip
import os
import sys
import time
from datetime import datetime, timezone

import requests

FEEDS = {
    "trip_updates": "https://gtfsrt.renfe.com/trip_updates.json",        # Rodalies/Cercanías: retards i cancel·lacions per tren
    "alerts": "https://gtfsrt.renfe.com/alerts.json",                    # Avisos d'incidències
    # Mapa en temps real de Renfe: posició i "retrasoMin" de cada tren. L'afegim perquè
    # des del 18/12/2026 trip_updates ja no porta el camp "delay".
    # Compte: després de mitjanit retrasoMin pot sortir desplaçat 1.440 min (24 h).
    "flota": "https://tiempo-real.renfe.com/renfe-visor/flota.json",
}

ara = datetime.now(timezone.utc)
errors = 0

for nom, url in FEEDS.items():
    # Fins a 3 intents: un error puntual de Renfe no ens ha de costar la captura
    for intent in range(1, 4):
        try:
            r = requests.get(url, timeout=20)
            r.raise_for_status()
            r.json()  # si no és JSON vàlid (p. ex. una pàgina d'error), també es reintenta
            break
        except (requests.RequestException, ValueError) as e:
            print(f"ERROR {nom} (intent {intent}): {e}")
            if intent < 3:
                time.sleep(10)
    else:  # cap dels 3 intents ha funcionat
        errors += 1
        continue
    carpeta = f"data/rodalies/{nom}/{ara:%Y-%m-%d}"
    os.makedirs(carpeta, exist_ok=True)
    with gzip.open(f"{carpeta}/{ara:%H%M%S}.json.gz", "wb") as f:
        f.write(r.content)
    print(f"OK {nom}: {len(r.content)} bytes")

# Només fallem si no s'ha pogut baixar cap feed
if errors == len(FEEDS):
    sys.exit(1)
