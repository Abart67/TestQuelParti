#!/usr/bin/env python3
"""Calcule M̄, Ō, S et les modalités A–D (niveaux 1 et 2) selon le protocole de classement.

Entrée : un fichier texte, une ligne par parti, champs séparés par des espaces :
    SIGLE  M/O  M/O  M/O ...
  - une note imputée finit par « * » (ex. 1/+2*) ;
  - « — » ou « - » : rien dans les sources (exclu des moyennes) ;
  - lignes vides et lignes commençant par « # » ignorées.
Exemple :
    LFI 2/+3 2/+3 2/+2 1/+1
    NE  1/-2 1/-2 1/-2 1/-2*

Score : S = Ō × (1 + M̄/3). Seuils (niveau 1) : A si S ≥ 4 ; B si 1,5 ≤ S < 4 ;
C si −2,25 < S < 1,5 ; D si S ≤ −2,25.
Niveau 2 : aucune modalité vide ; on coupe la voisine la plus peuplée à son plus grand écart
de S, le groupe du côté de la modalité vide y passe ; C garde le parti le plus proche de 0.
Cas limite : à moins de 0,25 d'un seuil, ou déplacé par le niveau 2.
Confiance plafonnée : « moyenne » si une note est imputée ou cas limite, « faible » si plus
de la moitié des notes renseignées sont imputées.
"""
import sys

SEUILS = (4.0, 1.5, -2.25)
ORDRE = "ABCD"


def lire(chemin):
    partis = []
    for ligne in open(chemin, encoding="utf-8"):
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#"):
            continue
        champs = ligne.split()
        sigle, notes = champs[0], []
        for c in champs[1:]:
            if c in ("—", "-", "–"):
                notes.append(None)
                continue
            imp = c.endswith("*")
            m, o = c.rstrip("*").replace("−", "-").split("/")
            notes.append((int(m), int(o), imp))
        partis.append((sigle, notes))
    return partis


def niveau1(s):
    if s >= 4:
        return "A"
    if s >= 1.5:
        return "B"
    if s > -2.25:
        return "C"
    return "D"


def niveau2(res):
    """res : liste de dicts triée par S décroissant ; modifie 'mod2' et 'deplace'."""
    for r in res:
        r["mod2"], r["deplace"] = r["mod1"], False
    for _ in range(4):
        groupes = {k: [r for r in res if r["mod2"] == k] for k in ORDRE}
        vides = [k for k in ORDRE if not groupes[k]]
        if not vides:
            return
        vide = vides[0]
        i = ORDRE.index(vide)
        voisines = [ORDRE[j] for j in (i - 1, i + 1) if 0 <= j < 4 and groupes[ORDRE[j]]]
        if not voisines:
            return
        v = max(voisines, key=lambda k: len(groupes[k]))
        g = sorted(groupes[v], key=lambda r: -r["S"])
        if len(g) < 2:
            return
        proche0 = min(g, key=lambda r: abs(r["S"])) if v == "C" else None
        vers_haut = ORDRE.index(vide) < ORDRE.index(v)  # la modalité vide est au-dessus
        meilleur = None
        for k in range(len(g) - 1):
            ecart = g[k]["S"] - g[k + 1]["S"]
            bouge = g[: k + 1] if vers_haut else g[k + 1:]
            if proche0 is not None and proche0 in bouge:
                continue
            if meilleur is None or ecart > meilleur[0]:
                meilleur = (ecart, bouge)
        if meilleur is None:
            return
        for r in meilleur[1]:
            r["mod2"], r["deplace"] = vide, True


def fmt(x, signe=True):
    t = f"{x:+.2f}" if signe else f"{x:.2f}"
    return t.replace(".", ",").replace("-", "−")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    res = []
    for sigle, notes in lire(sys.argv[1]):
        ok = [n for n in notes if n is not None]
        if not ok:
            res.append({"sigle": sigle, "notes": notes, "S": 0.0, "Mb": 0.0, "Ob": 0.0,
                        "mod1": "C", "vide": True, "imp": 0, "n": 0})
            continue
        mb = sum(n[0] for n in ok) / len(ok)
        ob = sum(n[1] for n in ok) / len(ok)
        s = ob * (1 + mb / 3)
        res.append({"sigle": sigle, "notes": notes, "Mb": mb, "Ob": ob, "S": s,
                    "mod1": niveau1(round(s, 6)), "vide": False,
                    "imp": sum(1 for n in ok if n[2]), "n": len(ok)})
    res.sort(key=lambda r: -r["S"])
    niveau2([r for r in res if not r["vide"]])
    for r in res:
        if r["vide"]:
            r["mod2"], r["deplace"] = "—", False
    nb = max(len(r["notes"]) for r in res)
    tete = ["Parti"] + [f"Ind. {i + 1}" for i in range(nb)] + ["M̄", "Ō", "S", "Niv. 1", "Niv. 2", "Plafond confiance"]
    print("| " + " | ".join(tete) + " |")
    print("|" + "---|" * len(tete))
    for r in res:
        cells = []
        for n in r["notes"] + [None] * (nb - len(r["notes"])):
            cells.append("—" if n is None else f"{n[0]}/{n[1]:+d}{'*' if n[2] else ''}".replace("-", "−").replace("+0", "0"))
        if r["vide"]:
            print("| " + " | ".join([r["sigle"]] + cells + ["—"] * 5 + ["non codable"]) + " |")
            continue
        limite = r["deplace"] or any(abs(r["S"] - t) < 0.25 for t in SEUILS)
        if r["imp"] * 2 > r["n"]:
            plafond = "faible"
        elif r["imp"] or limite:
            plafond = "moyenne"
        else:
            plafond = "haute"
        m1 = r["mod1"] + (", cas limite" if limite and not r["deplace"] else "")
        m2 = r["mod2"] + (", cas limite (niveau 2)" if r["deplace"] else "")
        print("| " + " | ".join([r["sigle"]] + cells + [fmt(r["Mb"], False), fmt(r["Ob"]), fmt(r["S"]), m1, m2, plafond]) + " |")
    print()
    for k in ORDRE:
        print(f"{k} : " + ", ".join(r["sigle"] for r in res if r["mod2"] == k))


if __name__ == "__main__":
    main()
