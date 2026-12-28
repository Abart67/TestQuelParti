"""Classe les sources de la base de la plus pertinente à la moins pertinente pour une requête (BM25).

Usage : python3 .claude/skills/coder-question/scripts/chercher_bm25.py "impôt fortune financière" [--parti RN] [--question Q1] [--n 10] [--par-parti]
Note chaque passage d'environ 120 mots ; une source vaut son meilleur passage. Accents, majuscules et
pluriels sont ignorés. Avec --parti, un passage d'une page à plusieurs partis doit citer le parti.
--par-parti donne les meilleures sources de chacun des 13 partis en une fois.
Le classement sert à choisir quoi lire : il ne prouve aucune position. Même cache que chercher_base.py.
"""
import argparse
import csv
import math
import os
import re
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, wait

from chercher_base import CSV, NOMS, texte

K1, B, FENETRE, PAS = 1.5, 0.75, 120, 90
VIDES = set("le la les l de des du d un une et ou a au aux en dans sur pour par qui que qu ce cet cette ces "
            "se sa son ses il elle ils elles est sont etre avec sans ne pas plus".split())


def mots(t):
    t = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    return [m[:-1] if len(m) > 3 and m[-1] in "sx" else m for m in re.findall(r"[a-z0-9]+", t) if m not in VIDES]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("requete")
    a.add_argument("--parti", choices=list(NOMS))
    a.add_argument("--question")
    a.add_argument("--n", type=int, default=10)
    a.add_argument("--par-parti", action="store_true")
    a = a.parse_args()
    q = set(mots(a.requete))
    if not q:
        raise SystemExit("Requête vide.")
    with open(CSV, encoding="utf-8-sig") as f:
        lignes = list(csv.DictReader(f))
    decoupe = lambda s: re.split(r"\s*;\s*", s or "")
    lignes = [r for r in lignes if (not a.parti or a.parti in decoupe(r["partis"]))
              and (not a.question or a.question in decoupe(r["questions"]))]
    ex = ThreadPoolExecutor(20)
    taches = [(r, ex.submit(texte, r["url"])) for r in lignes]
    wait([t for _, t in taches], timeout=60)
    passages, illisibles = [], []
    for r, t in taches:
        t = t.result() if t.done() and not t.exception() else ""
        if len(t) < 500:
            illisibles.append(r["id"])
            t = ""
        brut = (r["titre"] + " // " + t).split()
        for i in range(0, max(1, len(brut) - FENETRE + PAS), PAS):
            extrait = " ".join(brut[i:i + FENETRE])
            m = mots(extrait)
            c = Counter(x for x in m if x in q)
            passages.append((r, len(m), c, extrait if c else ""))
    total = len(passages)
    if not total:
        print("Aucune source.", flush=True)
        os._exit(0)
    moyenne = sum(p[1] for p in passages) / total
    df = Counter(x for p in passages for x in p[2])
    idf = {x: math.log(1 + (total - df[x] + 0.5) / (df[x] + 0.5)) for x in q}
    def classer(parti):
        meilleurs = {}
        for r, long, c, extrait in passages:
            if not c or (parti and parti not in decoupe(r["partis"])):
                continue
            if parti and r["partis"].strip() != parti and not re.search(NOMS[parti], extrait):
                continue
            s = sum(idf[x] * n * (K1 + 1) / (n + K1 * (1 - B + B * long / moyenne)) for x, n in c.items())
            if s > meilleurs.get(r["id"], (0,))[0]:
                meilleurs[r["id"]] = (s, r, extrait)
        return meilleurs

    def autour(extrait):
        """Montre le passage à partir des mots trouvés, et non depuis son début."""
        t = extrait.split()
        i = next((k for k, w in enumerate(t) if q & set(mots(w))), 0)
        return " ".join(t[max(0, i - 20):])[:420]

    meilleurs = {}
    for parti in (list(NOMS) if a.par_parti else [a.parti]):
        trouves = classer(parti)
        meilleurs.update(trouves)
        if a.par_parti:
            print(f"== {parti} ({len(trouves)} sources)")
        for s, r, extrait in sorted(trouves.values(), key=lambda v: -v[0])[:2 if a.par_parti else a.n]:
            print(f"{r['id']}  {s:.1f}  {r['date']}  {r['type']}  {r['titre'][:120]}\n    … {autour(extrait)}\n")
    print(f"{len(lignes)} sources cherchées, {len(meilleurs)} avec au moins un mot, "
          f"{len(illisibles)} illisibles (titre seul) : {illisibles[:30]}", flush=True)
    os._exit(0)


if __name__ == "__main__":
    main()
