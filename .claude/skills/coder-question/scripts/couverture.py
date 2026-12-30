#!/usr/bin/env python3
"""Affiche, pour une question, les sources déjà inscrites par parti et la position actuelle.

Usage : python3 couverture.py Q6 [--toutes]
        python3 couverture.py Q6.4        # un seul sous-indicateur, d'après les tags (« ? » : tag proposé, à vérifier)
  --toutes : liste aussi les sources de la question sans parti identifié.
La position actuelle donne, par sous-indicateur, l'orientation (lettre) et les moyens entre parenthèses
(donnees/positions.csv ; « – » : sans outil connu).
Lit application_test/donnees/{partis,sources}.csv (chemins relatifs à la racine du dépôt).
"""
import csv
import signal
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
    q, _, sous = args[0].upper().partition(".")
    complet = f"{q}.{sous}" if sous else ""
    partis = sorted(lire("partis.csv"), key=lambda r: int(r["ordre"]))
    pos = {}
    for r in lire("positions.csv"):
        if r["indicateur"] == complet or not complet and r["indicateur"].split(".")[0] == q:
            pos.setdefault(r["parti"], []).append(f"{r['modalite'] or '–'} ({r['moyens'] or '–'})")
    src = []
    for r in lire("sources.csv"):
        tags = [x.strip() for x in r.get("tags", "").split(";")]
        if complet and f"{complet}?" in tags:
            r["id"] += "?"
        if complet in tags or f"{complet}?" in tags if complet else q in [x.strip() for x in r.get("questions", "").split(";")]:
            src.append(r)
    src.sort(key=lambda r: r["id"].endswith("?"))
    print(f"{complet or q} : {len(src)} sources inscrites\n")
    print("| Parti | Position actuelle : orientation (moyens) | Sources de la base (id) |")
    print("|---|---|---|")
    for p in partis:
        s = p["sigle"]
        ids = [r["id"] for r in src if s in [x.strip() for x in r.get("partis", "").split(";")]]
        etat = ", ".join(pos.get(s, [])) or "—"
        print(f"| {s} | {etat} | {', '.join(ids) if ids else '**aucune**'} |")
    sans = [r["id"] for r in src if not r.get("partis", "").strip()]
    print(f"\nSources générales (sans parti) : {len(sans)}")
    if "--toutes" in sys.argv:
        for r in src:
            if not r.get("partis", "").strip():
                print(f"  {r['id']} {r['titre'][:90]} ({r['auteur_ou_media']})")


if __name__ == "__main__":
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    main()
