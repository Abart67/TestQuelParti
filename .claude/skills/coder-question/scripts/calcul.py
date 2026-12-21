#!/usr/bin/env python3
"""Calcule M̄, Ō, S et les modalités A–D (niveaux 1 et 2) selon le protocole de classement.

Entrée : un fichier texte, une ligne par parti, champs séparés par des espaces :
    SIGLE  M/O  M/O  M/O ...
  - une note imputée finit par « * » (ex. 1/+2*) ;
  - « — » ou « - » : rien dans les sources (exclu des moyennes) ;
  - « aj=+0,5 » (ou « aj=-1 ») : ajustement d'arbitrage, de −1 à +1 (0 par défaut), ajouté à Ō ;
  - une ligne « poids: 1 1 0,75 » (un poids par indicateur, dans l'ordre des colonnes, 1 par défaut) :
    M̄ et Ō deviennent des moyennes pondérées, Σ(poids × note) / Σ(poids des indicateurs renseignés) ;
  - « rev » : clause « position révolutionnaire » (indicateur binaire, 1 si présent, 0 sinon) :
    le score du parti est porté au maximum des autres partis du côté du pôle gauche, sans jamais
    le dépasser (S = max(S, S max des autres) ; à égalité, le parti « rev » est classé en tête) ;
  - une ligne « pole_gauche: A » (défaut) ou « pole_gauche: D » indique le pôle vers lequel joue
    la clause (D : S = min(S, S min des autres), parti « rev » classé en dernier à égalité) ;
  - lignes vides et lignes commençant par « # » ignorées.
Exemple :
    LFI 2/+3 2/+3 2/+2 1/+1
    NE  1/-2 1/-2 1/-2 1/-2*

Score : S = (Ō + aj) × (1 + M̄/3), avec Ō + aj borné à ±3. Seuils (niveau 1) : A si S ≥ 4 ; B si 1,5 ≤ S < 4 ;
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
POLE = "A"


def lire(chemin):
    global POLE
    partis, poids = [], []
    for ligne in open(chemin, encoding="utf-8"):
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#"):
            continue
        champs = ligne.split()
        if champs[0].lower().rstrip(":") == "pole_gauche":
            POLE = champs[1].upper()
            if POLE not in ("A", "D"):
                sys.exit("pole_gauche : A ou D")
            continue
        if champs[0].lower().rstrip(":") == "poids":
            poids = [float(c.replace(",", ".")) for c in champs[1:]]
            if any(w <= 0 for w in poids):
                sys.exit("poids : chaque poids doit être strictement positif")
            continue
        sigle, notes, aj = champs[0], [], 0.0
        rev = False
        for c in champs[1:]:
            if c.lower() == "rev":
                rev = True
                continue
            if c.lower().startswith("aj="):
                aj = float(c[3:].replace(",", ".").replace("−", "-"))
                if abs(aj) > 1:
                    sys.exit(f"{sigle} : ajustement hors de [−1 ; +1]")
                continue
            if c in ("—", "-", "–"):
                notes.append(None)
                continue
            imp = c.endswith("*")
            m, o = c.rstrip("*").replace("−", "-").split("/")
            notes.append((int(m), int(o), imp))
        partis.append((sigle, notes, aj, rev))
    return partis, poids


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
    partis, poids = lire(sys.argv[1])
    for sigle, notes, aj, rev in partis:
        w = [poids[i] if i < len(poids) else 1.0 for i in range(len(notes))]
        ok = [n for n in notes if n is not None]
        wok = [w[i] for i, n in enumerate(notes) if n is not None]
        if not ok:
            res.append({"sigle": sigle, "notes": notes, "S": 0.0, "Mb": 0.0, "Ob": 0.0,
                        "mod1": "C", "vide": True, "imp": 0, "n": 0, "aj": aj, "rev": rev})
            continue
        mb = sum(wi * n[0] for wi, n in zip(wok, ok)) / sum(wok)
        ob = sum(wi * n[1] for wi, n in zip(wok, ok)) / sum(wok)
        s = max(-3.0, min(3.0, ob + aj)) * (1 + mb / 3)
        res.append({"sigle": sigle, "notes": notes, "Mb": mb, "Ob": ob, "S": s, "aj": aj,
                    "rev": rev, "S0": s, "vide": False,
                    "imp": sum(1 for n in ok if n[2]), "n": len(ok)})
    # Clause « position révolutionnaire » : rejoindre le maximum (pôle gauche), sans le dépasser.
    autres = [r["S0"] for r in res if not r["vide"] and not r.get("rev")]
    for r in res:
        if r.get("rev") and not r["vide"] and autres:
            r["S"] = max(r["S0"], max(autres)) if POLE == "A" else min(r["S0"], min(autres))
    for r in res:
        if not r["vide"]:
            r["mod1"] = niveau1(round(r["S"], 6))
    signe = -1 if POLE == "A" else 1
    res.sort(key=lambda r: (-r["S"], signe * r.get("rev", False)))
    niveau2([r for r in res if not r["vide"]])
    for r in res:
        if r["vide"]:
            r["mod2"], r["deplace"] = "—", False
    nb = max(len(r["notes"]) for r in res)
    avec_aj = any(r["aj"] for r in res)
    avec_rev = any(r.get("rev") for r in res)
    tete = ["Parti"] + [f"Ind. {i + 1}" for i in range(nb)] + ["M̄", "Ō"] + (["Aj."] if avec_aj else []) + (["R"] if avec_rev else []) + ["S", "Niv. 1", "Niv. 2", "Plafond confiance"]
    print("| " + " | ".join(tete) + " |")
    print("|" + "---|" * len(tete))
    for r in res:
        cells = []
        for n in r["notes"] + [None] * (nb - len(r["notes"])):
            cells.append("—" if n is None else f"{n[0]}/{n[1]:+d}{'*' if n[2] else ''}".replace("-", "−").replace("+0", "0"))
        if r["vide"]:
            print("| " + " | ".join([r["sigle"]] + cells + ["—"] * (5 + avec_aj + avec_rev) + ["non codable"]) + " |")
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
        print("| " + " | ".join([r["sigle"]] + cells + [fmt(r["Mb"], False), fmt(r["Ob"])] + ([fmt(r["aj"])] if avec_aj else []) + ([("1" if r.get("rev") else "0")] if avec_rev else []) + [fmt(r["S"]) + (f" (clause R ; {fmt(r['S0'])} sans)" if r.get("rev") and r["S"] != r["S0"] else ""), m1, m2, plafond]) + " |")
    print()
    if poids:
        print("Poids des indicateurs : " + " ; ".join(f"Ind. {i + 1} = {fmt(x, False)}" for i, x in enumerate(poids)))
    for k in ORDRE:
        print(f"{k} : " + ", ".join(r["sigle"] for r in res if r["mod2"] == k))


if __name__ == "__main__":
    main()
