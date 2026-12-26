"""Classification descriptive des sous-thèmes de la version 3, comparée aux modalités actuelles.

Pour chaque sous-thème codé dans donnees_alt/mesures_v3.yaml : moyenne des codes (-2 gauche, +2 droite),
découpage en classes ordonnées à variance intra-classe minimale, sans classe d'un seul parti
(4 classes au plus), comparaison avec les k-médoïdes et les classifications hiérarchiques, et stabilité
quand on retire une mesure ou les positions imputées. N'écrit rien.
Usage, depuis application_test/ : python3 scripts_alt/classer_sous_themes.py
"""
import csv
import itertools as it
from collections import Counter
from pathlib import Path

import numpy as np
import yaml
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import cdist, pdist

RACINE = Path(__file__).resolve().parent.parent
P = "LO LFI PCF ECO PP LFH REN HOR LR NE DLF RN REC".split()
N = len(P)


def intra(v, g):
    return sum(((v[list(c)] - v[list(c)].mean(0)) ** 2).sum() for c in g)


def coupes(m, k):
    """Découpages en k classes contiguës sur la moyenne, au moins 2 partis, à moyenne égale même classe."""
    o = [int(i) for i in np.argsort(m, kind="stable")]
    for c in it.combinations(range(2, N - 1), k - 1):
        b = (0, *c, N)
        if min(b[i + 1] - b[i] for i in range(k)) < 2:
            continue
        if any(abs(m[o[x]] - m[o[x - 1]]) < 1e-9 for x in c):
            continue
        yield [o[b[i]:b[i + 1]] for i in range(k)]


def jenks(m, k):
    t = sorted(((intra(m, g), g) for g in coupes(m, k)), key=lambda x: x[0])
    return t


def medoides(D, k):
    """k-médoïdes exact, au moins deux partis par classe (affectation au médoïde le plus proche)."""
    best = None
    for c in it.combinations(range(N), k):
        a = D[:, c].argmin(1)
        for i, x in enumerate(c):
            a[x] = i
        if min(np.bincount(a, minlength=k)) < 2:
            continue
        s = D[np.arange(N), np.array(c)[a]].sum()
        if best is None or s < best[0] - 1e-9:
            best = (s, [[i for i in range(N) if a[i] == j] for j in range(k)])
    return best[1]


def ordonner(g, m):
    return sorted(([*sorted(c, key=lambda i: m[i])] for c in g), key=lambda c: m[c].mean())


def dire(g, m):
    return " | ".join(f"{'ABCD'[j] if len(g) <= 4 else j} : " + ", ".join(P[i] for i in c)
                      for j, c in enumerate(ordonner(g, m)))


def lettres(g, m):
    r = {}
    for j, c in enumerate(ordonner(g, m)):
        for i in c:
            r[P[i]] = "ABCD"[j]
    return r


def main():
    with open(RACINE / "donnees_alt" / "mesures_v3.yaml", encoding="utf-8") as f:
        d = yaml.safe_load(f)
    with open(RACINE / "donnees" / "positions.csv", encoding="utf-8-sig") as f:
        act = {(r["question"], r["parti"]): r["modalite"] for r in csv.DictReader(f)}
    for q in [x for x in d if isinstance(d[x], dict) and "mesures" in d[x]]:
        ms = d[q]["mesures"]
        X = np.array([[z["partis"][p][0] for z in ms] for p in P], float)
        imp = np.array([[z["partis"][p][1] == "imputée" for z in ms] for p in P])
        m = X.mean(1)
        D = cdist(X, X)
        print(f"\n===== {q}, {len(ms)} mesures")
        tot = ((m - m.mean()) ** 2).sum()
        for k in (2, 3, 4):
            t = jenks(m, k)
            print(f"  {k} classes, variance expliquée {1 - t[0][0] / tot:.2f} : {dire(t[0][1], m)}")
        t = jenks(m, 4)
        print(f"  2e découpage en 4 ({1 - t[1][0] / tot:.2f}) : {dire(t[1][1], m)}")
        print("  k-médoïdes :", dire(medoides(D, 4), m))
        for nom in ("ward", "average", "complete"):
            c = fcluster(linkage(pdist(X), nom), 4, "maxclust")
            print(f"  {nom} :", dire([[i for i in range(N) if c[i] == j] for j in sorted(set(c))], m))
        L = lettres(t[0][1], m)
        essais = []
        for j in range(len(ms)):
            v = np.delete(X, j, 1).mean(1)
            essais.append(lettres(jenks(v, 4)[0][1], v))
        w = np.where(imp, 0.5, 1.0)
        v = (X * w).sum(1) / w.sum(1)
        li = lettres(jenks(v, 4)[0][1], v)
        rangs = lambda s: {p: 1 + sum(s[x] < s[p] - 1e-9 for x in s) for p in s}
        r = rangs({p: m[i] for i, p in enumerate(P)})
        print("  parti moy rang nouvelle actuelle | stabilité (mesure retirée) | imputées à demi-poids | nb imputées")
        for i in np.argsort(m, kind="stable"):
            p = P[i]
            s = Counter(e[p] for e in essais)
            print(f"  {p:4} {m[i]:+.2f} {r[p]:2} {L[p]} {act[q, p]} {'' if L[p] == act[q, p] else '<<'}"
                  f" | {dict(s)} | {li[p]} | {imp[i].sum()} | {X[i].astype(int).tolist()}")


if __name__ == "__main__":
    main()
