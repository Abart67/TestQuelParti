"""ACP puis CAH à médoïdes, par sous-thème, en k classes (4 et 5), comparées aux lettres d'origine.

Données : codes de questions_v4.yaml (-2 à 2) pour les sous-thèmes qui y figurent ; sinon score de
notes_echelle.csv (moyenne de la position et des moyens, de -2 à 2). Avec --origine : O x (1 + M / 3), de -6 à 6. ACP non normée (même échelle partout),
colonnes multipliées par la racine de leur poids, 2 premières composantes. CAH : fusion qui augmente le moins
la somme des distances au médoïde. Partition finale : k-médoïdes exact sur les mêmes axes, avec au moins deux
partis par classe et les partis de mêmes codes dans la même classe. Case vide : moyenne du parti.
Descriptif : n'écrit rien et ne change aucune lettre.
Usage, depuis application_test/ : python3 scripts_alt/classer_acp.py [Q1 Q2 ...] [--origine] [Q2.1:DLF=C ...]
--origine : anciennes notes M/O partout. Q2.1:DLF=C : essai d'une autre réponse.
"""
import csv
import itertools as it
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import linear_sum_assignment

RACINE = Path(__file__).resolve().parent.parent
P = "LO LFI PCF ECO PP LFH REN HOR LR NE DLF RN REC".split()
N = len(P)
CODE = dict(zip("ABCD", (-2, -1, 1, 2)))


def lire(essais=(), origine=False):
    lettres = {(r["question"], r["parti"]): r["modalite"]
               for r in csv.DictReader(open(RACINE / "donnees/positions.csv", encoding="utf-8-sig"))}
    X, noms = {}, {}
    notes = defaultdict(dict)
    nom = "notes_indicateurs.csv" if origine else "notes_echelle.csv"
    for r in csv.DictReader(open(RACINE / "donnees_alt" / nom, encoding="utf-8-sig")):
        s = float(r["score"]) if not origine else float(r["O"]) * (1 + float(r["M"]) / 3) if r["O"] and r["M"] else np.nan
        notes[r["question"]][int(r["n_indicateur"]), r["indicateur"], float(r["poids"]), r["parti"]] = s
    for q, d in notes.items():
        ind = list(dict.fromkeys(k[:3] for k in d))
        m = np.array([[d.get((*i, p), np.nan) for i in ind] for p in P])
        m = np.where(np.isnan(m), np.nanmean(m, 1)[:, None], m)
        X[q], noms[q] = m * np.sqrt([i[2] for i in ind]), [i[1] for i in ind]
    if not origine:
        for q, st in yaml.safe_load(open(RACINE / "donnees_alt/questions_v4.yaml", encoding="utf-8")).items():
            rep = {(z["id"], p): z["partis"][p][0] for z in st["questions"] for p in P}
            for e in essais:
                cle, l = e.split("=")
                if tuple(cle.split(":")) in rep:
                    rep[tuple(cle.split(":"))] = l
            X[q] = np.array([[CODE[rep[z["id"], p]] for z in st["questions"]] for p in P], float)
            noms[q] = [z["id"] for z in st["questions"]]
    return X, noms, lettres


def acp(X, lettres):
    U, s, V = np.linalg.svd(X - X.mean(0), full_matrices=False)
    F = U * s
    if np.corrcoef(F[:, 0], lettres)[0, 1] < 0:
        F[:, 0] *= -1
        V[0] *= -1
    return F[:, :2], s ** 2 / (s ** 2).sum(), V[:2]


def distances(F):
    return np.linalg.norm(F[:, None] - F[None], axis=2)


def cah(D, k):
    cout = lambda g: D[np.ix_(g, g)].sum(1).min()
    C = [[i] for i in range(N)]
    while len(C) > k:
        _, i, j = min((round(cout(a + b) - cout(a) - cout(b), 9), i, j)
                      for (i, a), (j, b) in it.combinations(enumerate(C), 2))
        C[i] = sorted(C[i] + C.pop(j))
    return C


def kmedoides(D, k):
    """Optimum exact, au moins deux partis par classe, partis confondus regroupés."""
    U = []
    for i in range(N):
        g = next((u for u in U if D[u[0], i] < 1e-9), None)
        g.append(i) if g else U.append([i])
    n = np.array([len(u) for u in U])
    d = D[np.ix_([u[0] for u in U], [u[0] for u in U])]
    res = {}
    for c in it.combinations(range(len(U)), k):
        a = d[:, c].argmin(1)
        a[list(c)] = range(k)
        proche = d[np.arange(len(U)), np.array(c)[a]]
        seuls = [j for j in range(k) if n[c[j]] < 2]
        libres = [i for i in range(len(U)) if i not in c]
        if len(libres) < len(seuls):
            continue
        if seuls:
            sup = np.array([[(d[i, c[j]] - proche[i]) * n[i] for i in libres] for j in seuls])
            for j, i in zip(*linear_sum_assignment(sup)):
                a[libres[i]] = seuls[j]
        t = sum(d[i, c[a[i]]] * n[i] for i in range(len(U)))
        G = tuple(sorted(tuple(sorted(x for i in range(len(U)) if a[i] == j for x in U[i])) for j in range(k)))
        res[G] = min(t, res.get(G, 1e9))
    return sorted(res.items(), key=lambda z: z[1])[:2]


def silhouette(C, D):
    r = []
    for g in C:
        for i in g:
            if len(g) == 1:
                r.append(0)
                continue
            a = D[i, [j for j in g if j != i]].mean()
            b = min(D[i, list(h)].mean() for h in C if h is not g)
            r.append((b - a) / max(a, b) if max(a, b) else 0)
    return np.mean(r)


def dire(C, F, D):
    C = sorted(C, key=lambda g: F[list(g), 0].mean())
    txt = []
    for g in C:
        g = list(g)
        med = g[int(D[np.ix_(g, g)].sum(1).argmin())]
        txt.append(" ".join(P[i] + ("°" if i == med else "") for i in sorted(g, key=lambda i: F[i, 0])))
    return " | ".join(txt)


def main():
    args = sys.argv[1:]
    essais = [a for a in args if "=" in a]
    X, noms, L = lire(essais, "--origine" in args)
    demande = [a for a in args if a.startswith("Q") and "=" not in a]
    for q in demande or X:
        o = np.array([CODE[L[q, p]] for p in P], float)
        F, v, V = acp(X[q], o)
        D = distances(F)
        print(f"\n== {q} : axe 1 {v[0]:.0%}, axe 2 {v[1]:.0%} ; axe 2 = "
              + ", ".join(f"{n} {c:+.2f}" for n, c in zip(noms[q], V[1])))
        orig = [[i for i in range(N) if L[q, P[i]] == l] for l in "ABCD"]
        orig = [g for g in orig if g]
        print(f"  origine (silhouette {silhouette(orig, D):.2f}) : "
              + " | ".join(" ".join(P[i] for i in g) for g in orig))
        for k in (4, 5):
            res = kmedoides(D, k)
            (G, t), second = res[0], res[1:]
            c = cah(D, k)
            print(f"  k={k} (silhouette {silhouette(G, D):.2f}, coût {t:.2f}) : {dire(G, F, D)}")
            if sorted(map(tuple, c)) != sorted(G):
                print(f"      CAH seule ({silhouette(c, D):.2f}) : {dire(c, F, D)}")
            if second:
                print(f"      2e ({silhouette(second[0][0], D):.2f}, coût {second[0][1]:.2f}) : {dire(second[0][0], F, D)}")


if __name__ == "__main__":
    main()
