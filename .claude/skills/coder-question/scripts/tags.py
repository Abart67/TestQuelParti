#!/usr/bin/env python3
"""Remplit la colonne « tags » de sources.csv : les sous-indicateurs dont parle chaque source.

Usage : python3 tags.py                      # montre ce qui changerait
        python3 tags.py --ecrire             # écrit la colonne
        python3 tags.py --verifier P123 "Q12.1 ; Q12.3"    # inscrit des tags vérifiés par lecture de la source
« Q12.3 » est certain : une position de Q12.3 cite la source, ou quelqu'un l'a vérifié en la lisant.
« Q12.3? » est proposé par l'algorithme : il aide à chercher, sans rien prouver. Les tags certains ne sont jamais effacés.
Un tag dit de quoi parle la source, jamais dans quel sens elle va.
"""
import argparse
import csv
from collections import Counter, defaultdict

from moteur_recherche import DONNEES, Index, decoupe, lire_csv, tags_proposes

FICHIER = DONNEES / "sources.csv"


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--ecrire", action="store_true")
    a.add_argument("--verifier", nargs=2, metavar=("ID", "TAGS"))
    a = a.parse_args()
    lignes = lire_csv("sources.csv")
    ix = Index()
    rang = {i: k for k, i in enumerate(ix.ids_si)}
    if a.verifier:
        i, tags = a.verifier[0], decoupe(a.verifier[1])
        if (faux := [t for t in tags if t not in rang]) or i not in {s["id"] for s in lignes}:
            raise SystemExit(f"Inconnu : {faux or i}")
        for s in lignes:
            if s["id"] == i:
                s["tags"] = " ; ".join(sorted(tags, key=rang.get))
    else:
        cites = defaultdict(set)
        for r in lire_csv("positions.csv"):
            for i in decoupe(r["sources"]):
                cites[i].add(r["indicateur"])
        prop = {s["id"]: t for s, t in zip(ix.sources, tags_proposes(ix))}
        for s in lignes:
            avant = decoupe(s.get("tags", ""))
            surs = cites[s["id"]] | {t for t in avant if not t.endswith("?")}
            verifie = any(not t.endswith("?") for t in avant) and not any(t.endswith("?") for t in avant) and not cites[s["id"]] - set(avant)
            autres = [] if verifie else [t for t in prop.get(s["id"], []) if t not in surs][:max(0, 3 - len(surs))]
            s["tags"] = " ; ".join(sorted(surs, key=rang.get) + [t + "?" for t in sorted(autres, key=rang.get)])
    c = Counter("certain" if any(not t.endswith("?") for t in decoupe(s["tags"])) else "proposé" if s["tags"] else "aucun" for s in lignes)
    print(f"{len(lignes)} sources : {c['certain']} avec au moins un tag certain, {c['proposé']} avec des tags proposés seulement, "
          f"{c['aucun']} sans tag (aucune question inscrite)")
    if a.ecrire or a.verifier:
        with open(FICHIER, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(lignes[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(lignes)
        print("sources.csv écrit.")


if __name__ == "__main__":
    main()
