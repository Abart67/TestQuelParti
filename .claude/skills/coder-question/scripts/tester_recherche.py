#!/usr/bin/env python3
"""Mesure la recherche sur les positions « Solide » : une source citée apparaît-elle dans les 10 premiers résultats ?

Usage : python3 tester_recherche.py        (moins d'une minute ; à lancer après tout changement du moteur ou des champs lexicaux)
Deux jeux : mots courants (donnees/validation/requetes_recherche.yaml) et requêtes précises (justifications des positions).
Pour ne pas se flatter, l'essai ignore les tags tirés des positions (il les recalcule). En mots courants, il retire des champs
lexicaux les mots des requêtes d'essai ; en requête précise, la devinette n'apprend rien des positions du parti testé.
"""
import numpy as np
import yaml

from moteur_recherche import DONNEES, Index, NOMS, decoupe, exemples, lire_csv, racines, tags_proposes


def main():
    ix = Index()
    ix.tags = np.array([[i in t for i in ix.ids_si] for t in tags_proposes(ix)], dtype=np.float32)
    rang = {s["id"]: k for k, s in enumerate(ix.sources)}
    libre = yaml.safe_load((DONNEES / "validation" / "requetes_recherche.yaml").read_text(encoding="utf-8"))
    cas = []
    for r in lire_csv("positions.csv"):
        bons = {rang[i] for i in decoupe(r["sources"]) if i in rang and r["parti"] in ix.partis[rang[i]]}
        if r["confiance"] == "solide" and bons:
            cas.append((r["indicateur"], r["parti"], bons, r["justification"]))
    ps = {p: ix.passages(p) for p in NOMS}
    champs = [i["champ"] for i in ix.si]
    sans = []
    for i, c in zip(ix.ids_si, champs):
        interdits = set(racines(libre[i]))
        sans.append(" ".join(m for m in c.split() if not set(racines(m)) & interdits))

    def trouve(i, p, bons, q, tag=None):
        note = ix.chercher(q, p, tag=tag, passages=ps[p])["note"]
        return bool(set(np.argsort(-note, kind="stable")[:10]) & bons)

    res = {}
    ix.regler_champs(sans)
    ix.apprendre(exemples() + list(zip(ix.ids_si, sans)))
    for donne in (False, True):
        res["mots courants", donne] = [trouve(i, p, b, libre[i], i if donne else None) for i, p, b, _ in cas]
    devine = [ix.ids_si[ix.deviner(ix.etendre(q)).argmax()] == i for i, q in libre.items()]
    ix.regler_champs(champs)
    devine2 = []
    res["requête précise", False], res["requête précise", True] = [], []
    for parti in NOMS:
        ix.apprendre(exemples(sauf=parti) + list(zip(ix.ids_si, champs)))
        for i, p, b, j in cas:
            if p == parti:
                res["requête précise", False].append(trouve(i, p, b, j))
                res["requête précise", True].append(trouve(i, p, b, j, i))
                devine2.append(ix.ids_si[ix.deviner(ix.etendre(j)).argmax()] == i)
    print(f"{len(cas)} positions. Part des cas où une source citée est dans les 10 premiers résultats :")
    for (jeu, donne), v in sorted(res.items()):
        print(f"  {jeu:16s} sous-indicateur {'indiqué' if donne else 'deviné '} {np.mean(v):.1%}")
    print(f"Sous-indicateur deviné du premier coup : mots courants {np.mean(devine):.1%}, requête précise {np.mean(devine2):.1%}")


if __name__ == "__main__":
    main()
