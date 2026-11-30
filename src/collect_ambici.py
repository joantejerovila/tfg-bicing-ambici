import gzip
import os
from datetime import datetime, timezone

import requests

URL = "https://gbfs.nextbike.net/maps/gbfs/v2/nextbike_bs/ca/station_status.json"

ara = datetime.now(timezone.utc)

carpeta = f"data/ambici/{ara:%Y-%m-%d}"
os.makedirs(carpeta, exist_ok=True)

r = requests.get(URL, timeout=30)
r.raise_for_status()

with gzip.open(f"{carpeta}/{ara:%H%M%S}.json.gz", "wb") as f:
    f.write(r.content)
