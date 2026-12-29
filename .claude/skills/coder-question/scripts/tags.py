#!/usr/bin/env python3
"""Remplit la colonne « tags » de sources.csv : les sous-indicateurs dont parle chaque source.

Usage : python3 tags.py                      # montre ce qui changerait
        python3 tags.py --ecrire             # écrit la colonne
        python3 tags.py --a-verifier [--parti LO] [--question Q9] [--n 20]    # sources à relire, les plus utiles d'abord
        python3 tags.py --verifier P123 "Q12.1 ; Q12.3"    # inscrit des tags vérifiés par lecture de la source
« Q12.3 » est certain : une position de Q12.3 cite la source, ou quelqu'un l'a vérifié en la lisant.
« Q12.3? » est proposé par l'algorithme : il aide à chercher, sans rien prouver. Les tags certains ne sont jamais effacés.
« aucun » (--verifier P123 aucun) : source relue, qui ne parle d'aucun sous-indicateur ; rien n'est plus proposé pour elle.
Un tag dit de quoi parle la source, jamais dans quel sens elle va.
"""
import argparse
import csv
from collections import Counter, defaultdict

import archiver
from moteur_recherche import DONNEES, Index, decoupe, lire_csv, sous_indicateurs, tags_proposes

FICHIER = DONNEES / "sources.csv"


def a_verifier(lignes, parti, question, n):
    """Sources aux tags proposés, en commençant par celles qui peuvent étayer une position « Faible »."""
    faibles = {(r["indicateur"], r["parti"]) for r in lire_csv("positions.csv") if r["confiance"] != "solide"}
    etat = {i: r["etat"] for i, r in archiver.lire_etat().items()}
    out = []
    for s in lignes:
        doutes, partis = [t.rstrip("?") for t in decoupe(s["tags"]) if t.endswith("?")], decoupe(s["partis"])
        if doutes and etat.get(s["id"]) == "lisible" and (not parti or parti in partis) and (not question or question in decoupe(s["questions"])):
            utiles = [f"{t} {p}" for t in doutes for p in partis if (t, p) in faibles and (not parti or p == parti)]
            out.append((bool(utiles), s["date"][:4] >= "2025", len(partis) == 1, s["type"] in ("programme", "vote"), len(utiles), s, utiles))
    out.sort(key=lambda x: x[:5], reverse=True)
    print(f"{len(out)} sources lisibles aux tags à vérifier ; les {min(n, len(out))} premières :\n")
    for *_, s, utiles in out[:n]:
        print(f"{s['id']}  {s['date']}  {s['partis']}  {s['titre'][:110]}\n    tags : {s['tags']}"
              + (f"\n    pourrait étayer : {', '.join(utiles[:6])}" if utiles else ""))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--ecrire", action="store_true")
    a.add_argument("--verifier", nargs=2, metavar=("ID", "TAGS"))
    a.add_argument("--a-verifier", action="store_true")
    a.add_argument("--parti")
    a.add_argument("--question")
    a.add_argument("--n", type=int, default=20)
    a = a.parse_args()
    lignes = lire_csv("sources.csv")
    if a.a_verifier:
        return a_verifier(lignes, a.parti, a.question, a.n)
    rang = {i["id"]: k for k, i in enumerate(sous_indicateurs())}
    if a.verifier:
        i, tags = a.verifier[0], decoupe(a.verifier[1])
        if (faux := [t for t in tags if t not in rang and tags != ["aucun"]]) or not tags or i not in {s["id"] for s in lignes}:
            raise SystemExit(f"Inconnu : {faux or i}")
        cite = {r["indicateur"] for r in lire_csv("positions.csv") if i in decoupe(r["sources"])}
        if oublies := cite - set(tags):
            print(f"Gardés, car des positions citent {i} : {', '.join(sorted(oublies, key=rang.get))}. Le signaler si la source n'en parle pas.")
        for s in lignes:
            if s["id"] == i:
                s["tags"] = " ; ".join(sorted(cite | set(tags) - ({"aucun"} if cite else set()), key=lambda t: rang.get(t, -1)))
    else:
        ix, cites = Index(), defaultdict(set)
        for r in lire_csv("positions.csv"):
            for i in decoupe(r["sources"]):
                cites[i].add(r["indicateur"])
        prop = {s["id"]: t for s, t in zip(ix.sources, tags_proposes(ix))}
        for s in lignes:
            avant = decoupe(s.get("tags", ""))
            surs = cites[s["id"]] | {t for t in avant if not t.endswith("?") and t != "aucun"}
            if avant == ["aucun"] and not surs:
                continue
            verifie = any(not t.endswith("?") for t in avant) and not any(t.endswith("?") for t in avant) and not cites[s["id"]] - set(avant)
            autres = [] if verifie else [t for t in prop.get(s["id"], []) if t not in surs][:max(0, 3 - len(surs))]
            s["tags"] = " ; ".join(sorted(surs, key=rang.get) + [t + "?" for t in sorted(autres, key=rang.get)])
    c = Counter("aucun" if s["tags"] == "aucun" else "certain" if any(not t.endswith("?") for t in decoupe(s["tags"])) else "proposé" if s["tags"] else "aucun" for s in lignes)
    print(f"{len(lignes)} sources : {c['certain']} avec au moins un tag certain, {c['proposé']} avec des tags proposés seulement, "
          f"{c['aucun']} sans tag (aucune question inscrite, ou relues sans rien trouver)")
    if a.ecrire or a.verifier:
        with open(FICHIER, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(lignes[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(lignes)
        print("sources.csv écrit.")


if __name__ == "__main__":
    main()
