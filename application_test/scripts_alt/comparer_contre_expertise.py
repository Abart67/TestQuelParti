"""Compare les réponses d'un autre modèle à nos notes, et vérifie ses citations.

Usage, depuis application_test/ : python3 scripts_alt/comparer_contre_expertise.py REPONSE.txt [REPONSE2.txt …] [--csv=ecarts.csv]
Chaque fichier contient la réponse collée telle quelle (blocs CSV « grille » et « lettres »), pour une ou plusieurs questions.
Ne modifie aucune note : les écarts sont à arbitrer.
"""
import csv
import pickle
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
TEXTES = Path.home() / ".cache" / "sources_textes.pkl"
ORDRE = "LO LFI PCF ECO PP LFH REN HOR LR NE DLF RN REC".split()


def lire(nom):
    with open(RACINE / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def seuil(s):
    return "A" if s >= 4 else "B" if s >= 1.5 else "C" if s > -2.25 else "D"


def simple(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in t if not unicodedata.combining(c)))


def analyser(chemins):
    G, L, err = {}, {}, []
    for c in chemins:
        for ligne in Path(c).read_text(encoding="utf-8-sig").splitlines():
            if not re.match(r'"?Q\d+"?\s*;', ligne):
                continue
            v = [x.strip() for x in next(csv.reader([ligne], delimiter=";"))]
            if len(v) > 3 and v[1] in ORDRE:
                if v[2] in "ABCD" and v[2]:
                    L[v[0], v[1]] = v[2:] + [""] * 3
                else:
                    err.append(f"lettre illisible : {ligne[:80]}")
                continue
            try:
                m, o = int(v[3]), int(v[4].replace("−", "-"))
                assert v[2] in ORDRE and 0 <= m <= 3 and -3 <= o <= 3
                G[v[0], int(v[1].split(".")[-1]), v[2]] = [m, o] + v[5:] + [""] * 5
            except (ValueError, IndexError, AssertionError):
                err.append(f"ligne illisible : {ligne[:80]}")
    return G, L, err


def kappa(paires):
    """Kappa pondéré (poids quadratiques) entre deux séries de lettres A à D."""
    n = len(paires)
    a, b = [["ABCD".index(p[k]) for p in paires] for k in (0, 1)]
    obs = sum((x - y) ** 2 for x, y in zip(a, b)) / n
    att = sum((x - y) ** 2 for x in a for y in b) / n ** 2
    return 1 - obs / att if att else 1.0


def main():
    chemins = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not chemins:
        sys.exit(__doc__)
    G, L, err = analyser(chemins)
    N, poids = {}, defaultdict(dict)
    for r in lire("donnees_alt/notes_indicateurs.csv"):
        N[r["question"], int(r["n_indicateur"]), r["parti"]] = r
        poids[r["question"]][int(r["n_indicateur"])] = (float(r["poids"]), r["indicateur"])
    ref = {(r["question"], r["parti"]): r["modalite"] for r in lire("donnees/positions.csv")}
    T = pickle.load(open(TEXTES, "rb")) if TEXTES.exists() else {}
    ids = {r["id"] for r in lire("donnees/sources.csv")}
    ecarts = []
    for q in sorted({k[0] for k in G} | {k[0] for k in L}, key=lambda x: int(x[1:])):
        print(f"\n=== {q}")
        absents = [f"{k}/{p}" for k in poids[q] for p in ORDRE if (q, k, p) not in G]
        if absents:
            print("cases absentes :", len(absents), absents[:15])
        cases = [(k, p) for k in poids[q] for p in ORDRE if (q, k, p) in G and N[q, k, p]["O"] != ""]
        d = [G[q, k, p][1] - int(N[q, k, p]["O"]) for k, p in cases]
        if d:
            print(f"O identique : {sum(x == 0 for x in d)}/{len(d)} ; à 1 près : {sum(abs(x) <= 1 for x in d)}/{len(d)} ; "
                  f"écart moyen {sum(d) / len(d):+.2f}")
        lignes, paires = [], {"score": [], "directe": []}
        for p in ORDRE:
            ks = [k for k in poids[q] if (q, k, p) in G]
            s = calc = None
            if len(ks) == len(poids[q]):
                w = sum(poids[q][k][0] for k in ks)
                m, o = (sum(poids[q][k][0] * G[q, k, p][i] for k in ks) / w for i in (0, 1))
                s = o * (1 + m / 3)
                calc = seuil(s)
                paires["score"].append((N[q, 1, p]["modalite_seuils"], calc))
            directe = L.get((q, p), [""])[0]
            if directe:
                paires["directe"].append((ref[q, p], directe))
            diff = [] if not directe or directe == ref[q, p] else ["LETTRE"]
            lignes.append(f"{p:4} nous {ref[q, p]} (S {float(N[q, 1, p]['S']):+.2f}) | lui {directe or '?'}"
                          + (f" (S {s:+.2f}, seuil {calc})" if calc else "") + (" <- écart" if diff else ""))
            for k in ks:
                n, g = N[q, k, p], G[q, k, p]
                if n["O"] == "":
                    continue
                oo = int(n["O"])
                if abs(g[1] - oo) >= 2 or g[1] * oo < 0:
                    ecarts.append([q, k, poids[q][k][1], p, f"{n['M']}/{oo:+d}", f"{g[0]}/{g[1]:+d}", "oui" if n["imputee"] == "1" else "",
                                   "signe opposé" if g[1] * oo < 0 else "écart de 2 ou plus", *g[2:7]])
        print("\n".join(lignes))
        for nom, x in paires.items():
            if x:
                print(f"accord des lettres ({nom}) : {sum(a == b for a, b in x)}/{len(x)}, kappa {kappa(x):.2f}")
    print("\n=== Citations")
    bilan = defaultdict(list)
    for (q, k, p), g in G.items():
        src, cit = g[3], g[4]
        if not cit:
            continue
        sid = re.match(r"[A-Z]+\d+$", src)
        if not sid:
            bilan["source web, à vérifier à la main"].append(f"{q}.{k} {p} {src[:70]}")
        elif src not in ids:
            bilan["IDENTIFIANT INCONNU"].append(f"{q}.{k} {p} {src}")
        else:
            morceaux = [simple(x) for x in re.split(r"\[?…\]?|\.\.\.|\(…\)", cit) if len(simple(x)) > 8]
            t = simple(T.get(src) or "")
            ok = bool(morceaux) and all(x in t for x in morceaux)
            bilan["retrouvée mot pour mot" if ok else "INTROUVABLE dans la source" if t else "source illisible"].append(f"{q}.{k} {p} {src}")
    for k, v in bilan.items():
        print(f"{k} : {len(v)}", "" if k.startswith("retrouvée") else v[:12])
    print("\n=== Écarts à arbitrer :", len(ecarts))
    for e in ecarts:
        print(f"{e[0]}.{e[1]} {e[2]} | {e[3]} | nous {e[4]}{'*' if e[6] else ''}, lui {e[5]} | {e[7]} | {e[8]} {e[9]} | {e[12]}")
    for a in sys.argv[1:]:
        if a.startswith("--csv="):
            with open(a[6:], "w", encoding="utf-8-sig", newline="") as f:
                csv.writer(f, delimiter=";").writerows(
                    [["question", "n", "indicateur", "parti", "nous", "autre", "imputee", "type", "nature", "source", "citation",
                      "confiance", "motif"]] + ecarts)
    print("\nerreurs de lecture :", err or "aucune")


if __name__ == "__main__":
    main()
