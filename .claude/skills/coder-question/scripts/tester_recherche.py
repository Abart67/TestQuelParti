#!/usr/bin/env python3
"""Mesure la recherche sur les positions « Solide » : une source citée apparaît-elle dans les 10 premiers résultats ?

Usage : python3 tester_recherche.py        (environ une minute ; à lancer après tout changement du moteur ou des champs lexicaux)
Deux jeux : mots courants (donnees/validation/requetes_recherche.yaml) et requêtes précises (justifications des positions).
Pour ne pas se flatter, l'essai ignore les tags tirés des positions (il les recalcule) et, en mots courants, retire du champ
lexical du bon sous-indicateur les mots de la requête.
"""
import re

import numpy as np
import yaml

from moteur_recherche import DONNEES, Index, decoupe, lire_csv, racines, tags_proposes


def main():
    ix = Index()
    prop = tags_proposes(ix)
    ix.tags = np.array([[i in t for i in ix.ids_si] for t in prop], dtype=np.float32)
    rang = {s["id"]: k for k, s in enumerate(ix.sources)}
    libre = yaml.safe_load((DONNEES / "validation" / "requetes_recherche.yaml").read_text(encoding="utf-8"))
    cas = []
    for r in lire_csv("positions.csv"):
        bons = {rang[i] for i in decoupe(r["sources"]) if i in rang and r["parti"] in ix.partis[rang[i]]}
        if r["confiance"] == "solide" and bons:
            cas.append((r["indicateur"], r["parti"], bons, r["justification"]))
    ps = {p: ix.passages(p) for p in {c[1] for c in cas}}
    champs = [i["champ"] for i in ix.si]
    print(f"{len(cas)} positions. Part des cas où une source citée est dans les 10 premiers résultats :")
    for nom, precis in (("mots courants", False), ("requête précise", True)):
        for libelle, donne in (("sous-indicateur deviné", False), ("sous-indicateur indiqué", True)):
            trouve, actuel = [], None
            for i, p, bons, justif in cas:
                q = justif if precis else libre[i]
                if not precis and actuel != i:
                    r, k, actuel = set(racines(q)), ix.ids_si.index(i), i
                    ix.regler_champs([" ".join(m for m in c.split() if not set(racines(m)) & r) if j == k else c for j, c in enumerate(champs)])
                note = ix.chercher(q, p, tag=i if donne else None, passages=ps[p])[0]
                trouve.append(bool(set(np.argsort(-note, kind="stable")[:10]) & bons))
            ix.regler_champs(champs)
            print(f"  {nom:16s} {libelle:24s} {np.mean(trouve):.1%}", flush=True)


if __name__ == "__main__":
    main()
