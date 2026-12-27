"""Notes de chaque parti sur l'échelle −2, −1, 1, 2 (position et moyens), pour les 67 indicateurs.

Position : la réponse A, B, C ou D du parti à la question de l'indicateur (questions_v4.yaml pour Q1 à Q4,
questions_alt.txt et positions_alt.csv pour Q5 à Q17). Moyens : convertis de l'ancienne note M (0 à 3), côté de la position :
2 si rupture (M = 3) ou si M est le plus élevé de ce côté sur l'indicateur (M ≥ 1), 1 sinon. Conversion à relire.
Les questions rangées sous « retirees » dans questions_v4.yaml (Q1.4 TVA) ne sont ni codées ni comptées.
Les notes de moyens relues (moyens_revus.csv, Q1 et Q5 pour l'instant) remplacent la conversion.
Écrit donnees_alt/notes_echelle.csv et, avec --odt, notice/classification_echelle.odt. Ne touche pas à donnees/.
Usage, depuis application_test/ : python3 scripts_alt/coder_echelle.py [--odt]
"""
import csv
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
ALT = RACINE / "donnees_alt"
CODE = {"A": -2, "B": -1, "C": 1, "D": 2}
ORDRE = "LO LFI PCF ECO PP LFH REN HOR LR NE DLF RN REC".split()
CHAMPS = "question n_indicateur indicateur poids parti reponse position moyens score statut ancien_M ancien_O alerte moyens_origine".split()


def lire(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def retirees():
    """Questions sorties du questionnaire, gardées pour mémoire dans questions_v4.yaml : {(Q1, 4)}."""
    D = yaml.safe_load((ALT / "questions_v4.yaml").read_text(encoding="utf-8"))
    return {(q, int(x["id"].split(".")[1])) for q, t in D.items() for x in t.get("retirees", [])}


def questions():
    """{(Q5, 1): {question, A, B, C, D}} : les questions et réponses montrées au répondant."""
    T, cle = {}, None
    for ligne in (ALT / "questions_alt.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\[(Q\d+)\.(\d+)\] (.*)", ligne)
        if m:
            cle = m[1], int(m[2])
            T[cle] = {"question": m[3].strip()}
        elif cle and re.match(r"[ABCD] ", ligne):
            T[cle][ligne[0]] = ligne[2:].split(" | ")[0].strip()
    for q, t in yaml.safe_load((ALT / "questions_v4.yaml").read_text(encoding="utf-8")).items():
        for x in t["questions"]:
            T[q, int(x["id"].split(".")[1])] = {k: x[k] for k in ("question", "A", "B", "C", "D")}
    for k in retirees():
        T.pop(k, None)
    return T


def reponses():
    """{(Q5, 1, REN): (lettre, statut)}"""
    R = {}
    for r in lire(ALT / "positions_alt.csv"):
        st = [n for n, c in (("clause révolutionnaire", "clause_R"), ("imputée", "note_imputee"), ("à vérifier", "a_verifier"))
              if r[c] == "1"]
        q, k = r["question"].split(".")
        R[q, int(k), r["parti"]] = r["option"], ", ".join(st)
    for q, t in yaml.safe_load((ALT / "questions_v4.yaml").read_text(encoding="utf-8")).items():
        for x in t["questions"]:
            for p, v in x["partis"].items():
                R[q, int(x["id"].split(".")[1]), p] = v[0], (v[1] or "").replace("clause", "clause révolutionnaire")
    return R


def coder():
    R, ancien, groupe, hors = reponses(), {}, defaultdict(list), retirees()
    revus = {(r["question"], int(r["n_indicateur"]), r["parti"]): int(r["moyens"]) for r in lire(ALT / "moyens_revus.csv")}
    for r in lire(ALT / "notes_indicateurs.csv"):
        k = r["question"], int(r["n_indicateur"]), r["parti"]
        if k[:2] in hors:
            continue
        ancien[k] = r
        if r["M"] != "":
            groupe[k[0], k[1], CODE[R[k][0]] > 0].append(int(r["M"]))
    L = []
    for k in sorted(ancien, key=lambda k: (int(k[0][1:]), k[1], ORDRE.index(k[2]))):
        r, (lettre, statut) = ancien[k], R[k]
        pos = CODE[lettre]
        cote = 1 if pos > 0 else -1
        m = int(r["M"]) if r["M"] != "" else 0
        moy = cote * (2 if m == 3 or 1 <= m == max(groupe[k[0], k[1], cote > 0], default=0) else 1)
        moy = revus.get(k, moy)
        o = int(r["O"]) if r["O"] != "" else 0
        L.append(dict(question=k[0], n_indicateur=k[1], indicateur=r["indicateur"], poids=r["poids"], parti=k[2], reponse=lettre,
                      position=pos, moyens=moy, score=f"{(pos + moy) / 2:g}", statut=statut, ancien_M=r["M"], ancien_O=r["O"],
                      alerte="côté opposé à l'ancienne note" if o * pos > 0 else "",
                      moyens_origine="relue" if k in revus else "convertie"))
    return L


def signe(x):
    return f"{float(x):+g}".replace("-", "−").replace("+", "").replace(".", ",")


def markdown(L, T):
    Y = yaml.safe_load((RACINE / "donnees/questions.yaml").read_text(encoding="utf-8"))
    S = ["---", "title: Classification sur l'échelle −2, −1, 1, 2", "---", """
# Lire ce document

Chaque indicateur est une question à quatre réponses. La réponse d'un parti est sa **note de position** : A = −2, B = −1, C = 1, D = 2.

- **−2** : rupture à gauche avec le cadre actuel, ou position la plus à gauche.
- **−1** : statu quo progressiste, ou changement modéré s'il existe une position plus à gauche.
- **1** : statu quo conservateur, ou changement modéré s'il existe une position plus à droite.
- **2** : rupture à droite avec le cadre actuel, ou position la plus à droite.

Après chaque parti, entre parenthèses : sa **note de moyens**, sur la même échelle. Elle est relue pour la fiscalité (Q1) et l'immigration (Q5) ;
ailleurs, elle est convertie automatiquement de l'ancienne note M et reste à relire. Pour la défense, l'Europe et le commerce, « à gauche » se lit « vers A » et « à droite » « vers D ».

**?** : position à vérifier. **\\*** : position imputée. **R** : clause révolutionnaire. **≠** : côté opposé à l'ancienne note, à arbitrer.
"""]
    G = defaultdict(list)
    for r in L:
        G[r["question"], r["n_indicateur"], r["reponse"]].append(r)
    for t in Y["themes"]:
        S.append(f"\n# {t['nom']}\n")
        for q in (q for q in Y["questions"] if q["theme"] == t["id"]):
            S.append(f"\n## {q['id']} {q['titre_court']}\n")
            for (qq, k), x in sorted(T.items(), key=lambda i: i[0][1]):
                if qq != q["id"]:
                    continue
                nom = next(r["indicateur"] for r in L if (r["question"], r["n_indicateur"]) == (qq, k))
                S += [f"\n### {qq}.{k} {nom}\n", f"**{x['question']}**\n", "| Note | Réponse montrée au répondant | Partis (moyens) |", "|:-:|:-----------|:--------|"]
                for a, c in CODE.items():
                    ps = [r["parti"] + "".join(m for m, s in (("?", "vérifier"), ("\\*", "imputée"), (" R", "clause")) if s in r["statut"])
                          + (" ≠" if r["alerte"] else "") + f" ({signe(r['moyens'])})" for r in G[qq, k, a]]
                    S.append(f"| {signe(c)} | {a}. {x[a]} | {', '.join(ps) or '—'} |")
    return "\n".join(S)


def main():
    L, T = coder(), questions()
    cles = {(r["question"], r["n_indicateur"]) for r in L}
    print(len(L), "notes ;", len(cles), "indicateurs ; questions manquantes :", [k for k in cles if set("ABCD") - set(T.get(k, {}))] or "aucune")
    with open(ALT / "notes_echelle.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, CHAMPS)
        w.writeheader()
        w.writerows(L)
    n = defaultdict(int)
    for r in L:
        n[r["question"], r["n_indicateur"], r["reponse"]] += 1
    print("réponses sans parti :", [f"{q}.{k} {a}" for q, k in sorted(cles) for a in CODE if not n[q, k, a]] or "aucune")
    print("réponses à un seul parti :", [f"{q}.{k} {a}" for q, k in sorted(cles) for a in CODE if n[q, k, a] == 1] or "aucune")
    print("statuts :", {s: sum(s in r["statut"] for r in L) for s in ("à vérifier", "imputée", "clause")})
    print("position et ancienne note de côtés opposés :", sum(bool(r["alerte"]) for r in L))
    for r in L:
        if r["alerte"]:
            print(f"   {r['question']}.{r['n_indicateur']} {r['indicateur']} | {r['parti']} {r['reponse']} ({r['position']}) | ancien M/O {r['ancien_M']}/{r['ancien_O']} {r['statut']}")
    ref = {(r["question"], r["parti"]): r["modalite"] for r in lire(RACINE / "donnees/positions.csv")}
    print("score moyen par question (− vers A, + vers D), lettre d'origine entre crochets, inversions :")
    for q in sorted({k[0] for k in cles}, key=lambda x: int(x[1:])):
        s = {p: sum(float(r["poids"]) * float(r["score"]) for r in L if (r["question"], r["parti"]) == (q, p))
             / sum(float(r["poids"]) for r in L if (r["question"], r["parti"]) == (q, p)) for p in ORDRE}
        inv = [f"{a}/{b}" for a in ORDRE for b in ORDRE if ref[q, a] < ref[q, b] and s[a] > s[b] + 1e-9]
        print("  ", q, " ".join(f"{p}[{ref[q, p]}]{s[p]:+.1f}" for p in sorted(ORDRE, key=s.get)), "| inversions", inv or 0)
    if "--odt" in sys.argv:
        cible = RACINE / "notice" / "classification_echelle.odt"
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "n.md"
            md.write_text(markdown(L, T), encoding="utf-8")
            subprocess.run(["pandoc", str(md), "--toc", "--toc-depth=2", "-s", "-o", str(cible)], check=True)
        subprocess.run([sys.executable, str(Path(__file__).with_name("remplir_table.py")), str(cible)], check=True)
        print(cible)


if __name__ == "__main__":
    main()
