"""Desa l'horari programat (GTFS) NOMÉS de la RG1 i l'R11, i només si ha canviat.

Per què: des del 18/12/2026 Renfe ja no envia el camp "delay" a trip_updates.
El retard es calcula com: hora prevista d'arribada - hora programada. Sense
l'horari vigent de cada dia, no es pot calcular. L'horari sencer ocupa 16 MB;
el de Girona, molt poc, i per això el podem comprovar a cada torn (~6 h).
"""
import csv
import glob
import io
import os
import sys
import zipfile
from datetime import datetime, timezone

LINIES = ("RG1", "R11")
CARPETA = "data/horari_girona"


def filtrar(zip_bytes):
    """Retorna {nom_fitxer: text csv} amb les files de la RG1 i l'R11."""
    z = zipfile.ZipFile(io.BytesIO(zip_bytes))

    def files(nom, clau, bona):
        with z.open(nom) as f:
            lector = csv.reader(io.TextIOWrapper(f, "utf-8-sig"))
            cap = [c.strip() for c in next(lector)]
            i = cap.index(clau)
            return cap, sorted([c.strip() for c in fila] for fila in lector if len(fila) > i and bona(fila[i].strip()))

    def columna(taula, nom):
        cap, dades = taula
        return {fila[cap.index(nom)] for fila in dades}

    trips = files("trips.txt", "trip_id", lambda x: x.endswith(LINIES))
    if not trips[1]:
        raise ValueError("cap tren RG1/R11 a l'horari: potser Renfe ha canviat el format")
    viatges, serveis, rutes = (columna(trips, c) for c in ("trip_id", "service_id", "route_id"))
    hores = files("stop_times.txt", "trip_id", lambda x: x in viatges)
    parades = columna(hores, "stop_id")
    taules = {
        "trips.txt": trips,
        "stop_times.txt": hores,
        "calendar.txt": files("calendar.txt", "service_id", lambda x: x in serveis),
        "routes.txt": files("routes.txt", "route_id", lambda x: x in rutes),
        "stops.txt": files("stops.txt", "stop_id", lambda x: x in parades),
    }
    if "calendar_dates.txt" in z.namelist():  # excepcions (festius), si mai n'hi ha
        taules["calendar_dates.txt"] = files("calendar_dates.txt", "service_id", lambda x: x in serveis)
    sortida = {}
    for nom, (cap, dades) in taules.items():
        text = io.StringIO()
        csv.writer(text, lineterminator="\n").writerows([cap] + dades)
        sortida[nom] = text.getvalue()
    return sortida


def main():
    if len(sys.argv) > 1:  # per provar-ho amb un fitxer local
        contingut = open(sys.argv[1], "rb").read()
    else:
        import requests
        r = requests.get("https://ssl.renfe.com/ftransit/Fichero_CER_FOMENTO/fomento_transit.zip", timeout=120)
        r.raise_for_status()
        contingut = r.content
    nou = filtrar(contingut)

    desats = sorted(glob.glob(f"{CARPETA}/*.zip"))
    if desats:
        with zipfile.ZipFile(desats[-1]) as z:
            if {n: z.read(n).decode() for n in z.namelist()} == nou:
                print("Horari sense canvis des de", desats[-1])
                return
    os.makedirs(CARPETA, exist_ok=True)
    desti = f"{CARPETA}/{datetime.now(timezone.utc):%Y-%m-%d_%H%M%S}.zip"
    with zipfile.ZipFile(desti + ".tmp", "w", zipfile.ZIP_DEFLATED) as z:
        for nom, text in nou.items():
            z.writestr(nom, text)
    os.replace(desti + ".tmp", desti)  # així mai queda un fitxer a mitges
    print("Horari nou desat:", desti, os.path.getsize(desti), "bytes")


if __name__ == "__main__":
    main()
