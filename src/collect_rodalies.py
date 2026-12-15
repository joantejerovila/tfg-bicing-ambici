"""Descarrega els feeds GTFS-RT de Renfe i els desa tal com arriben (JSON comprimit).

Es desen TOTS els trens (no filtrem Girona) perquè encara no sabem quins
trip_id corresponen a la RG1 i l'R11. Hora del nom de fitxer: UTC.
"""
import gzip
import os
import sys
from datetime import datetime, timezone

import requests

FEEDS = {
    "trip_updates": "https://gtfsrt.renfe.com/trip_updates.json",        # Rodalies/Cercanías: retards i cancel·lacions per tren
    "trip_updates_LD": "https://gtfsrt.renfe.com/trip_updates_LD.json",  # Mitja i llarga distància
    "alerts": "https://gtfsrt.renfe.com/alerts.json",                    # Avisos d'incidències
}

ara = datetime.now(timezone.utc)
errors = 0

for nom, url in FEEDS.items():
    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
    except requests.RequestException as e:
        print(f"ERROR {nom}: {e}")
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
