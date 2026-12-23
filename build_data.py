#!/usr/bin/env python3
"""Auteur : Claude (2026-12-23). Fabrique data/stations.json à partir des fichiers IRVE nationaux
(transport.data.gouv.fr) : bornes CCS >= 50 kW, regroupées par station, + statut dynamique agrégé.
Usage : python3 build_data.py [--static st.csv --dynamic dyn.csv] (sinon téléchargement)."""
import csv, json, re, sys, os, argparse, urllib.request, datetime, collections
from datetime import timezone
csv.field_size_limit(10**9)
STATIC = "https://transport.data.gouv.fr/resources/84013/download"
DYN = "https://transport.data.gouv.fr/resources/84098/download"
MOTORWAY_A = re.compile(r"(?<![A-Za-z0-9])A ?\d{1,2}[a-zA-Z]?(?![A-Za-z0-9])")  # code autoroute (A31, A 40...) sensible à la casse
MOTORWAY_W = re.compile(r"\bautoroute\b|\baire d[eu's ]", re.I)
def is_motorway(t): return bool(MOTORWAY_A.search(t) or MOTORWAY_W.search(t))

def fetch(url, path):
    urllib.request.urlretrieve(url, path)

def parse_ts(s):
    try:
        t = datetime.datetime.fromisoformat(s.strip().replace(" ", "T"))
        return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)
    except Exception:
        return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--static"); ap.add_argument("--dynamic"); ap.add_argument("--out", default="data/stations.json")
    a = ap.parse_args()
    if not a.static: a.static = "/tmp/irve_static.csv"; fetch(STATIC, a.static)
    if not a.dynamic: a.dynamic = "/tmp/irve_dyn.csv"; fetch(DYN, a.dynamic)
    dyn = {}
    for r in csv.DictReader(open(a.dynamic, encoding="utf-8", errors="replace")):
        dyn[r["id_pdc_itinerance"]] = r
    stations = {}
    for r in csv.DictReader(open(a.static, encoding="utf-8", errors="replace")):
        try:
            pw = float(r["puissance_nominale"]); la = float(r["consolidated_latitude"]); lo = float(r["consolidated_longitude"])
        except Exception:
            continue
        if pw < 50 or r["prise_type_combo_ccs"] != "true": continue
        if not (41 <= la <= 51.5 and -5.5 <= lo <= 9.8): continue
        sid = r["id_station_itinerance"] or r["id_pdc_itinerance"]
        s = stations.setdefault(sid, {"n": r["nom_station"][:60], "o": (r["nom_operateur"] or r["nom_enseigne"])[:30],
            "a": r["adresse_station"][:90], "la": round(la, 5), "lo": round(lo, 5), "p": 0, "k": 0,
            "i": [], "f": 0, "b": 0, "u": 0, "x": 0, "t": None, "hw": 0, "pr": r["tarification"][:60] if r["tarification"] else ""})
        s["p"] = max(s["p"], pw); s["k"] += 1; s["i"].append(r["id_pdc_itinerance"])
        d = dyn.get(r["id_pdc_itinerance"])
        if not d: s["u"] += 1; continue
        if d["etat_pdc"] == "hors_service": s["x"] += 1
        elif d["occupation_pdc"] == "libre" and d["etat_pdc"] == "en_service": s["f"] += 1
        elif d["occupation_pdc"] == "occupe": s["b"] += 1
        else: s["u"] += 1
        t = parse_ts(d["horodatage"])
        if t and (s["t"] is None or t > parse_ts(s["t"])): s["t"] = t.isoformat(timespec="seconds")
        s["hw"] = 1 if is_motorway(s["n"] + " " + s["a"]) else s["hw"]
    out = sorted(stations.values(), key=lambda s: (s["la"], s["lo"]))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump({"generated": datetime.datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "source": "Base nationale consolidée IRVE (transport.data.gouv.fr)", "stations": out},
              open(a.out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(out), "stations,", os.path.getsize(a.out) // 1024, "Ko")

main()
