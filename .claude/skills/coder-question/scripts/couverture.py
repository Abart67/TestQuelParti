#!/usr/bin/env python3
"""Affiche, pour un sujet ou une question, les sources déjà inscrites par parti et la position actuelle.

Usage : python3 couverture.py S6 [--toutes]     # un sujet entier
        python3 couverture.py S6.4        # une seule question, d'après les tags (« ? » : tag proposé, à vérifier)
  --toutes : liste aussi les sources sans parti identifié.
La position actuelle donne, par question, l'orientation (lettre) et les moyens entre parenthèses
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
    sujet, _, rang = args[0].upper().partition(".")
    question = f"{sujet}.{rang}" if rang else ""
    partis = sorted(lire("partis.csv"), key=lambda r: int(r["ordre"]))
    pos = {}
    for r in lire("positions.csv"):
        if r["question"] == question or not question and r["question"].split(".")[0] == sujet:
            pos.setdefault(r["parti"], []).append(f"{r['modalite'] or '–'} ({r['moyens'] or '–'})")
    src = []
    for r in lire("sources.csv"):
        tags = [x.strip() for x in r.get("tags", "").split(";")]
        if question and f"{question}?" in tags:
            r["id"] += "?"
        if question in tags or f"{question}?" in tags if question else sujet in [x.strip() for x in r.get("sujets", "").split(";")]:
            src.append(r)
    src.sort(key=lambda r: r["id"].endswith("?"))
    print(f"{question or sujet} : {len(src)} sources inscrites\n")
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
