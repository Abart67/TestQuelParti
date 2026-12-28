"""Compare les réponses d'un autre modèle à nos notes (échelle −2, −1, 1, 2) et vérifie ses citations.

Usage, depuis application_test/ : python3 scripts_alt/comparer_contre_expertise.py REPONSE.txt [REPONSE2.txt …] [--csv=ecarts.csv]
Chaque fichier contient la réponse collée telle quelle, pour un ou plusieurs thèmes. Avec les réponses de deux modèles,
lancer le script une fois par modèle. Ne modifie aucune note : les écarts sont à arbitrer.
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
ECHELLE = (-2, -1, 1, 2)
LETTRE = dict(zip(ECHELLE, "ABCD"))


def lire(nom):
    with open(RACINE / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def simple(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in t if not unicodedata.combining(c)))


def analyser(chemins):
    G, err = {}, []
    for c in chemins:
        for ligne in Path(c).read_text(encoding="utf-8-sig").splitlines():
            if not re.match(r'"?Q\d+"?\s*;', ligne):
                continue
            v = [x.strip() for x in next(csv.reader([ligne], delimiter=";"))] + [""] * 5
            try:
                k = v[0], int(v[1].split(".")[-1]), v[2]
                pos, moy = (int(x.replace("−", "-")) for x in v[3:5])
                assert v[2] in ORDRE and pos in ECHELLE and moy in ECHELLE
                if k in G:
                    err.append(f"doublon (la dernière ligne compte) : {ligne[:70]}")
                G[k] = dict(position=pos, moyens=moy, nature=v[5], source=v[6], citation=v[7], confiance=v[8], motif=v[9])
            except (ValueError, AssertionError):
                err.append(f"ligne illisible : {ligne[:80]}")
    return G, err


def kappa(paires):
    """Kappa pondéré (poids quadratiques) sur les quatre réponses : 1 accord parfait, 0 accord dû au hasard."""
    a, b = [[ECHELLE.index(p[k]) for p in paires] for k in (0, 1)]
    obs = sum((x - y) ** 2 for x, y in zip(a, b)) / len(a)
    att = sum((x - y) ** 2 for x in a for y in b) / len(a) ** 2
    return 1 - obs / att if att else 1.0


def accord(nom, paires):
    n = len(paires)
    print(f"  {nom} : même note {sum(a == b for a, b in paires)}/{n} ; même côté {sum(a * b > 0 for a, b in paires)}/{n} ; "
          f"kappa {kappa(paires):.2f} ; décalage moyen {sum(b - a for a, b in paires) / n:+.2f} (+ : plus vers D que nous)")


def main():
    chemins = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not chemins:
        sys.exit(__doc__)
    G, err = analyser(chemins)
    N = {(r["question"], int(r["n_indicateur"]), r["parti"]): r for r in lire("donnees_alt/notes_echelle.csv")}
    inconnues = [k for k in G if k not in N]
    if inconnues:
        err.append(f"indicateurs inconnus : {inconnues[:10]}")
    ecarts = []
    for q in sorted({k[0] for k in G if k in N}, key=lambda x: int(x[1:])):
        cles = [k for k in N if k[0] == q]
        absents = [f"{k}/{p}" for _, k, p in (c for c in cles if c not in G)]
        print(f"\n=== {q}", f"| cases absentes : {len(absents)} {absents[:15]}" if absents else "")
        ici = [k for k in cles if k in G]
        for note in ("position", "moyens"):
            accord(note, [(int(N[k][note]), G[k][note]) for k in ici])
        for k in ici:
            n, g = N[k], G[k]
            a, b = int(n["position"]), g["position"]
            if a != b:
                ecarts.append(dict(ordre=0 if a * b < 0 else 1, question=q, n=k[1], indicateur=n["indicateur"], parti=k[2],
                                   nous=f"{LETTRE[a]} ({a})", autre=f"{LETTRE[b]} ({b})", type="côté opposé" if a * b < 0 else "un cran, même côté",
                                   notre_statut=n["statut"], **{c: g[c] for c in ("nature", "source", "citation", "confiance", "motif")}))
    manquantes = [f"{q}.{k} {p}" for (q, k, p), g in G.items() if "manquante" in g["motif"].lower()]
    if manquantes:
        print("\nRéponse manquante selon l'autre modèle :", manquantes)
    print("\n=== Citations")
    T = pickle.load(open(TEXTES, "rb")) if TEXTES.exists() else {}
    ids, bilan, PAR_PARTI = set(), defaultdict(list), defaultdict(list)
    for r in lire("donnees/sources.csv"):
        ids.add(r["id"])
        for p in re.split(r"\s*;\s*", r["partis"]):
            PAR_PARTI[p].append(r["id"])
    for (q, k, p), g in G.items():
        src, cit = g["source"], g["citation"]
        if not cit:
            continue
        if not re.match(r"[A-Z]+\d+$", src):
            bilan["source web, à vérifier à la main"].append(f"{q}.{k} {p} {src[:70]}")
        elif src not in ids:
            bilan["IDENTIFIANT INCONNU"].append(f"{q}.{k} {p} {src}")
        else:
            morceaux = [simple(x) for x in re.split(r"\[?…\]?|\[?\.\.\.\]?", cit) if len(simple(x)) > 8]
            t = simple(T.get(src) or "")
            ok = bool(morceaux) and all(x in t for x in morceaux)
            if not ok and morceaux:  # numéro de page au milieu de la phrase, ou mauvais identifiant
                sans = lambda x: re.sub(r"\d+|\s", "", x)
                if all(sans(x) in sans(t) for x in morceaux):
                    ok = True
                else:
                    vraie = next((s for s in PAR_PARTI[p] if all(x in simple(T.get(s) or "") for x in morceaux)), None)
                    if vraie:
                        bilan["MAUVAIS IDENTIFIANT (citation réelle)"].append(f"{q}.{k} {p} {src} → {vraie}")
                        continue
            bilan["retrouvée mot pour mot" if ok else "INTROUVABLE dans la source" if t else "source illisible"].append(f"{q}.{k} {p} {src}")
    for k, v in bilan.items():
        print(f"{k} : {len(v)}", "" if k.startswith("retrouvée") else v[:12])
    ecarts.sort(key=lambda e: e["ordre"])
    print("\n=== Écarts de position à arbitrer :", len(ecarts), "dont côté opposé :", sum(not e["ordre"] for e in ecarts))
    for e in ecarts:
        print(f"{e['question']}.{e['n']} {e['indicateur']} | {e['parti']} | nous {e['nous']}{' ' + e['notre_statut'] if e['notre_statut'] else ''}, "
              f"lui {e['autre']} | {e['type']} | {e['nature']} {e['source']} {e['confiance']} | {e['motif']}")
    for a in sys.argv[1:]:
        if a.startswith("--csv=") and ecarts:
            with open(a[6:], "w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, list(ecarts[0])[1:], delimiter=";", extrasaction="ignore")
                w.writeheader()
                w.writerows(ecarts)
    print("\nerreurs de lecture :", err or "aucune")


if __name__ == "__main__":
    main()
