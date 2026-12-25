"""Extrait les notes M/O par parti et indicateur (version alternative du questionnaire).

Sources : tableaux « Exemple : Qn » de METHODOLOGIE.md, et donnees_alt/notes_q3.txt pour Q3
(qui n'a pas de tableau). Écrit donnees_alt/notes_indicateurs.csv et vérifie que M̄, Ō et S
recalculés égalent les tableaux et que les modalités des tableaux égalent positions.csv.
Ne modifie ni donnees/ ni METHODOLOGIE.md.

Usage, depuis application_test/ : python3 scripts_alt/extraire_notes.py
"""
import csv
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
METH = RACINE / "METHODOLOGIE.md"
POS = RACINE / "donnees" / "positions.csv"
Q3 = RACINE / "donnees_alt" / "notes_q3.txt"
SORTIE = RACINE / "donnees_alt" / "notes_indicateurs.csv"

# Poids des indicateurs fixés par l'utilisateur (1 par défaut), dans l'ordre des colonnes.
POIDS = {"Q12": [1, 1, .75], "Q11": [1, 1, .5, .75, 1], "Q13": [1, 1, .75, 1],
         "Q9": [1, 1, .75, .75], "Q10": [1, 1, 1, .75, .75], "Q15": [1, .75, 1, 1],
         "Q14": [1, 1, .75, .75], "Q17": [.75, 1, 1, .75], "Q16": [1, 1, 1, .75]}
REV = {("Q17", "LO")}  # clause « position révolutionnaire » retenue par l'utilisateur
CHAMPS = ["question", "n_indicateur", "indicateur", "poids", "parti", "M", "O", "imputee",
          "ajustement", "rev", "S", "modalite_seuils", "modalite_actuelle"]


def num(s):
    return float(s.replace("−", "-").replace("+", "").replace(",", ".").strip())


def lettre(s):
    return "A" if s >= 4 else "B" if s >= 1.5 else "C" if s > -2.25 else "D"


def score(notes, poids, aj):
    ok = [(w, m, o) for w, (m, o, _) in zip(poids, notes) if m is not None]
    sw = sum(w for w, _, _ in ok)
    mb = sum(w * m for w, m, _ in ok) / sw
    ob = sum(w * o for w, _, o in ok) / sw
    return max(-3, min(3, ob + aj)) * (1 + mb / 3)


def note(cell):
    cell = cell.strip()
    if cell in ("—", "-", ""):
        return (None, None, None)
    imp = cell.endswith("*")
    m, o = cell.rstrip("*").split("/")
    return (int(num(m)), int(num(o)), int(imp))


def lire_tableaux():
    sections, cur = {}, None
    for l in METH.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"\*\*Exemple : (Q\d+) ", l)
        if m:
            cur = m.group(1)
            sections[cur] = []
            continue
        if l.startswith("## "):
            cur = None
        if cur and l.startswith("|"):
            sections[cur].append(l)
    out = {}
    for q, lignes in sections.items():
        hdr = [c.strip() for c in lignes[0].strip("|").split("|")]
        im = hdr.index("M̄")
        inds = hdr[1:im]
        partis = {}
        for l in lignes[2:]:
            c = [x.strip() for x in l.strip("|").split("|")]
            aj = num(c[hdr.index("Aj.")]) if "Aj." in hdr else 0.0
            partis[c[0]] = dict(notes=[note(x) for x in c[1:im]], aj=aj, rev=(q, c[0]) in REV,
                                stab=num(c[hdr.index("S")].split(" ")[0]),
                                mod=c[hdr.index("Modalité")][0])
        out[q] = dict(inds=inds, poids=POIDS.get(q, [1] * len(inds)), partis=partis)
    return out


def lire_q3():
    inds, poids, partis = None, None, {}
    for l in Q3.read_text(encoding="utf-8").split("\n"):
        l = l.split("#")[0].strip()
        if not l:
            continue
        if l.startswith("indicateurs:"):
            inds = [x.strip() for x in l.split(":", 1)[1].split("|")]
        elif l.startswith("poids:"):
            poids = [num(x) for x in l.split()[1:]]
        else:
            t = l.split()
            aj = next((num(x[3:]) for x in t if x.startswith("aj=")), 0.0)
            notes = [note(x) for x in t[1:] if "/" in x]
            partis[t[0]] = dict(notes=notes, aj=aj, rev="rev" in t, stab=None, mod=None)
    return {"Q3": dict(inds=inds, poids=poids, partis=partis)}


def main():
    pos = {(r["question"], r["parti"]): r["modalite"]
           for r in csv.DictReader(open(POS, encoding="utf-8-sig"))}
    data = {**lire_tableaux(), **lire_q3()}
    lignes, alertes = [], []
    for q in sorted(data, key=lambda x: int(x[1:])):
        d = data[q]
        s = {p: score(v["notes"], d["poids"], v["aj"]) for p, v in d["partis"].items()}
        for p, v in d["partis"].items():
            if v["rev"]:
                s[p] = max(s[p], max(x for k, x in s.items() if k != p))
        for p, v in d["partis"].items():
            act = pos.get((q, p), "?")
            if v["stab"] is not None and abs(v["stab"] - s[p]) > 0.011:
                alertes.append(f"{q} {p} : S recalculé {s[p]:.2f} ≠ tableau {v['stab']:.2f}")
            if v["mod"] is not None and v["mod"] != act:
                alertes.append(f"{q} {p} : tableau {v['mod']} ≠ positions.csv {act}")
            for i, (ind, w, (m, o, imp)) in enumerate(zip(d["inds"], d["poids"], v["notes"]), 1):
                lignes.append(dict(question=q, n_indicateur=i, indicateur=ind, poids=w, parti=p,
                                   M="" if m is None else m, O="" if o is None else o,
                                   imputee="" if imp is None else imp, ajustement=v["aj"],
                                   rev=int(v["rev"]), S=round(s[p], 2),
                                   modalite_seuils=lettre(s[p]), modalite_actuelle=act))
    with open(SORTIE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CHAMPS, lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    qs = sorted({r["question"] for r in lignes}, key=lambda x: int(x[1:]))
    print(f"{len(lignes)} lignes, {len(qs)} questions : {', '.join(qs)}")
    print(f"cases vides : {sum(1 for r in lignes if r['M'] == '')} ; "
          f"imputées : {sum(1 for r in lignes if r['imputee'] == 1)}")
    ecarts = sorted({(r["question"], r["parti"], r["modalite_seuils"], r["modalite_actuelle"])
                     for r in lignes if r["modalite_seuils"] != r["modalite_actuelle"]})
    print(f"modalités hors seuils (niveau 2 ou classification) : {len(ecarts)}")
    for e in ecarts:
        print("   {} {} : seuils {} → actuelle {}".format(*e))
    for a in alertes:
        print("ALERTE", a)
    return 1 if alertes else 0


if __name__ == "__main__":
    sys.exit(main())
