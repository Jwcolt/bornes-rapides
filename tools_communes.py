#!/usr/bin/env python3
"""Auteur : Claude (2026-12-23). Fabrique data/communes.json (liste embarquée des communes de France) à partir de
geo.api.gouv.fr. Exécuté à la main, le résultat est commité : l'app n'interroge aucun service pour les destinations.
Format : [[nom, dept, lat, lon, population], ...] triées par population décroissante."""
import json, sys
src = sys.argv[1]
rows = []
for c in json.load(open(src, encoding="utf-8")):
    ctr = (c.get("centre") or {}).get("coordinates")
    if not ctr: continue
    rows.append([c["nom"], c.get("codeDepartement", ""), round(ctr[1], 4), round(ctr[0], 4), c.get("population") or 0])
rows.sort(key=lambda r: -r[4])
json.dump(rows, open("data/communes.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(rows), "communes")
