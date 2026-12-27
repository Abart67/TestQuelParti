"""Pertinence de chaque question dans son sous-thème (descriptif, n'écrit rien).

Trois critères, de 0 à 1 : lien avec les lettres d'origine (corrélation de rang, 40 %), séparation des partis
(répartition entre les quatre réponses, 35 %), solidité (part des notes ni imputées ni à vérifier, 25 %).
La clause révolutionnaire, décidée par l'utilisateur, ne compte pas comme une fragilité.
Affiche aussi le lien avec les autres questions du sous-thème, l'effet du retrait de la question sur le lien
entre la moyenne du sous-thème et les lettres, et le rang quand on change les poids.
Usage, depuis application_test/ : python3 scripts_alt/pertinence.py
"""
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
P = "LO LFI PCF ECO PP LFH REN HOR LR NE DLF RN REC".split()
POIDS = {"base": (.40, .35, .25), "égaux": (1 / 3, 1 / 3, 1 / 3), "lien": (.6, .2, .2), "solidité": (.25, .25, .5)}


def lire(p):
    return list(csv.DictReader(open(RACINE / p, encoding="utf-8-sig")))


def rho(x, y):
    rang = lambda v: [sum(b < a for b in v) + sum(b == a for b in v) / 2 for a in v]
    x, y = rang(x), rang(y)
    mx, my = sum(x) / len(x), sum(y) / len(y)
    d = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / d if d else 0


def main():
    ref = {(r["question"], r["parti"]): ord(r["modalite"]) for r in lire("donnees/positions.csv")}
    V, nom, frag = defaultdict(dict), {}, Counter()
    for r in lire("donnees_alt/notes_echelle.csv"):
        k = r["question"], int(r["n_indicateur"])
        V[k][r["parti"]], nom[k] = int(r["position"]), r["indicateur"]
        frag[k] += "imputée" in r["statut"] or "à vérifier" in r["statut"]
    R = {}
    for k, v in V.items():
        x, let = [v[p] for p in P], [ref[k[0], p] for p in P]
        freres = [j for j in V if j[0] == k[0]]
        moy = lambda js: [round(sum(V[j][p] for j in js) / len(js), 9) for p in P]
        autres = [j for j in freres if j != k]
        R[k] = dict(lien=rho(x, let), sep=-sum(n / 13 * math.log(n / 13, 4) for n in Counter(x).values()), frag=frag[k],
                    freres=rho(x, moy(autres)), avec=rho(moy(freres), let), sans=rho(moy(autres), let))
    for n, (a, b, c) in POIDS.items():
        for r in R.values():
            r["score " + n] = a * abs(r["lien"]) + b * r["sep"] + c * (1 - r["frag"] / 13)
        for i, k in enumerate(sorted(R, key=lambda k: -R[k]["score " + n]), 1):
            R[k]["rang " + n] = i
    for q in sorted({k[0] for k in R}, key=lambda q: int(q[1:])):
        ks = sorted((k for k in R if k[0] == q), key=lambda k: -R[k]["score base"])
        print(f"\n{q} : lien de la moyenne avec les lettres {R[ks[0]]['avec']:.2f}")
        for k in ks:
            r = R[k]
            print(f"  {k[1]} {nom[k][:32]:32} {r['score base']:.2f} | lien {r['lien']:.2f} sép {r['sep']:.2f} fragiles {r['frag']}"
                  f" | autres {r['freres']:.2f} | sans elle {r['sans']:.2f} ({r['sans'] - r['avec']:+.2f})"
                  f" | rangs {' '.join(str(r['rang ' + n]) for n in POIDS)}")


if __name__ == "__main__":
    main()
