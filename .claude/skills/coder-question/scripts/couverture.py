#!/usr/bin/env python3
"""Affiche, pour une question, les sources déjà inscrites par parti et la position actuelle.

Usage : python3 couverture.py Q6 [--toutes]
  --toutes : liste aussi les sources de la question sans parti identifié.
Lit application_test/donnees/{partis,positions,sources}.csv (chemins relatifs à la racine du dépôt).
"""
import csv
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
DONNEES = RACINE / "application_test" / "donnees"


def lire(nom):
    with open(DONNEES / nom, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    q = args[0].upper()
    partis = sorted(lire("partis.csv"), key=lambda r: int(r["ordre"]))
    pos = {r["parti"]: r for r in lire("positions.csv") if r["question"] == q}
    src = [r for r in lire("sources.csv")
           if q in [x.strip() for x in r.get("questions", "").split(";")]]
    print(f"{q} : {len(src)} sources inscrites\n")
    print("| Parti | Position actuelle | Sources de la base (id) |")
    print("|---|---|---|")
    for p in partis:
        s = p["sigle"]
        ids = [r["id"] for r in src if s in [x.strip() for x in r.get("partis", "").split(";")]]
        cur = pos.get(s)
        etat = f"{cur['modalite']} ({cur['confiance']})" if cur else "—"
        print(f"| {s} | {etat} | {', '.join(ids) if ids else '**aucune**'} |")
    sans = [r["id"] for r in src if not r.get("partis", "").strip()]
    print(f"\nSources générales (sans parti) : {len(sans)}")
    if "--toutes" in sys.argv:
        for r in src:
            if not r.get("partis", "").strip():
                print(f"  {r['id']} {r['titre'][:90]} ({r['auteur_ou_media']})")


if __name__ == "__main__":
    main()
