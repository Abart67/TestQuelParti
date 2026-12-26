"""Génère notice/classification_mo.odt : classification d'origine (notes M/O), question par question.

Pour chaque question : indicateurs, puis chaque modalité avec son texte, ses partis et leurs notes par indicateur.
Tout vient des fichiers existants (questions.yaml, positions.csv, notes_indicateurs.csv, notice_contenu.yaml).
Usage, depuis application_test/ : python3 scripts_alt/generer_notice_mo.py
"""
import csv
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
CIBLE = RACINE / "notice" / "classification_mo.odt"
INTRO = """
# Lire ce document

Chaque parti reçoit deux notes par indicateur, écrites **M / O**.

- **M, ampleur du changement** : 0 aucun changement du droit ; 1 changement ciblé ; 2 refonte large ;
  3 rupture (Constitution, abrogation, interdiction).
- **O, orientation**, de −3 à +3 : le signe donne le côté (décrit pour chaque indicateur) ; 1 ajustement,
  2 changement de structure, 3 changement de modèle.
- **S, score** : S = moyenne des O × (1 + moyenne des M / 3), avec les poids indiqués.
- **Seuils** : A à partir de +4 ; B de +1,5 à +4 ; C de −2,25 à +1,5 ; D à −2,25 ou moins. La lettre retenue peut
  différer du seuil : aucune modalité vide, aucun parti seul, arbitrages. Ces cas sont marqués « ≠ seuil ».
- **\\*** : note imputée, sans source directe. **R** : clause « position révolutionnaire ». **aj.** : ajustement d'arbitrage,
  ajouté à la moyenne des O.

La lettre de `positions.csv` est celle qui compte.
"""


def lire(chemin):
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fr(x, signe=True):
    x = float(x)
    s = "0" if not x else f"{x:+.2f}" if signe else f"{x:g}"
    return s.replace(".", ",").replace("-", "−")


def note(r):
    if r["O"] == "":
        return "—"
    o = int(r["O"])
    return f"{r['M']} / {'0' if o == 0 else f'{o:+d}'.replace('-', '−')}" + ("\\*" if r["imputee"] == "1" else "")


def main():
    Y = yaml.safe_load(open(RACINE / "donnees/questions.yaml", encoding="utf-8"))
    C = yaml.safe_load(open(RACINE / "donnees_alt/notice_contenu.yaml", encoding="utf-8"))
    N, erreurs, sortie = defaultdict(dict), [], [INTRO]
    for r in lire(RACINE / "donnees_alt/notes_indicateurs.csv"):
        N[r["question"]].setdefault(r["parti"], []).append(r)
    P = lire(RACINE / "donnees/positions.csv")
    cle_q, cle_p, cle_m = list(P[0])[1], list(P[0])[0], list(P[0])[2]
    lettre = {(r[cle_q], r[cle_p]): r[cle_m] for r in P}
    themes = {t["id"]: t.get("nom") or t.get("titre") or t["id"] for t in Y["themes"]}
    vu = None
    for q in sorted(Y["questions"], key=lambda q: list(themes).index(q["theme"])):
        i, notes = q["id"], N[q["id"]]
        if q["theme"] != vu:
            vu = q["theme"]
            sortie.append(f"\n# {themes[vu]}\n")
        inds = [(r["indicateur"], r["poids"]) for r in next(iter(notes.values()))]
        sortie += [f"\n## {i} {q['titre_court']}\n", f"**{q['question']}**\n", "**Indicateurs**\n"]
        desc = C[i]["indicateurs"]
        if len(desc) != len(inds):
            erreurs.append(f"{i} : {len(desc)} descriptions pour {len(inds)} indicateurs")
        for (nom, poids), d in zip(inds, desc):
            sortie.append(f"- **{d[0]}** (poids {fr(poids, False)}) : {d[1]} Côté + : {d[2]} Côté − : {d[3]}")
        for m, v in q["modalites"].items():
            ps = [p for p in notes if lettre.get((i, p)) == m]
            ps.sort(key=lambda p: -float(notes[p][0]["S"]))
            sortie += [f"\n### {i} {m}. {v['libelle']}\n", " ".join(v["detail"].split()) + "\n"]
            sortie.append("| Parti | " + " | ".join(d[0] for d in desc) + " | S |")
            sortie.append("|:--|" + ":-:|" * (len(inds) + 1))
            for p in ps:
                r0 = notes[p][0]
                marque = " R" if r0["rev"] == "1" else ""
                if float(r0["ajustement"] or 0):
                    marque += f" (aj. {fr(r0['ajustement'])})"
                if r0["modalite_seuils"] != m:
                    marque += f" (≠ seuil {r0['modalite_seuils']})"
                sortie.append(f"| {p} | " + " | ".join(note(r) for r in notes[p]) + f" | {fr(r0['S'])}{marque} |")
        absents = [p for p in notes if lettre.get((i, p)) not in q["modalites"]]
        if len(notes) != 13 or absents:
            erreurs.append(f"{i} : {len(notes)} partis, sans lettre : {absents}")
    print("erreurs :", erreurs or "aucune")
    if erreurs:
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        md = Path(tmp) / "n.md"
        md.write_text("---\ntitle: Classification d'origine (notes M/O)\n---\n" + "\n".join(sortie), encoding="utf-8")
        subprocess.run(["pandoc", str(md), "--toc", "--toc-depth=2", "-s", "-o", str(CIBLE)], check=True)
        if "--md" in sys.argv:
            print(md.read_text(encoding="utf-8"))
    subprocess.run([sys.executable, str(Path(__file__).with_name("remplir_table.py")), str(CIBLE)], check=True)
    print(CIBLE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
