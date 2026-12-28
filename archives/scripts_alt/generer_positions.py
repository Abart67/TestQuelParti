"""Génère positions_indicateurs.ods : notes M/O de chaque parti sur chaque indicateur.

Usage, depuis application_test/ : python3 scripts_alt/generer_positions.py
(relancer d'abord scripts_alt/extraire_notes.py si les notes ont changé).
"""
import csv
import subprocess
import tempfile
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

RACINE = Path(__file__).resolve().parent.parent
ALT = RACINE / "donnees_alt"


def lire(chemin):
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def seuil(s):
    return "A" if s >= 4 else "B" if s >= 1.5 else "C" if s > -2.25 else "D"


def feuille(wb, titre, entetes, lignes, largeurs):
    ws = wb.create_sheet(titre)
    ws.append(entetes)
    for l in lignes:
        ws.append(l)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDDDDD")
    for row in ws.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, w in enumerate(largeurs, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "B2"
    return ws


def main():
    notes = lire(ALT / "notes_indicateurs.csv")
    pos = {(r["question"], r["parti"]): r for r in lire(RACINE / "donnees" / "positions.csv")}
    sources = {r["id"]: r for r in lire(RACINE / "donnees" / "sources.csv")}
    wb = Workbook()
    wb.remove(wb.active)
    aide = [
        ["Chaque case d'indicateur : M/O puis la lettre qu'aurait l'indicateur seul (seuils sur S = O × (1 + M/3))."],
        ["Ces lettres par indicateur sont PROVISOIRES : elles ne traitent ni les modalités vides ni les partis seuls (étape 2 non validée)."],
        ["* : note imputée, sans source directe. — : case vide."],
        ["Modalité = modalité actuelle de positions.csv (elle fait foi). Les sources sont rattachées au parti et à la question, pas à l'indicateur."],
        ["Fichier généré : ne pas l'éditer à la main, corriger les notes dans les fichiers sources puis relancer le script."],
    ]
    feuille(wb, "Lisez-moi", ["Lecture du fichier"], aide, [120])
    questions = sorted({r["question"] for r in notes}, key=lambda q: int(q[1:]))
    utilisees = set()
    for q in questions:
        rq = [r for r in notes if r["question"] == q]
        inds = sorted({(int(r["n_indicateur"]), r["indicateur"], float(r["poids"])) for r in rq})
        partis = list(dict.fromkeys(r["parti"] for r in rq))
        partis.sort(key=lambda p: -float(next(r["S"] for r in rq if r["parti"] == p)))
        entetes = ["Parti"] + [f"{n}. {nom} (poids {w:g})".replace(".", ",") if w != 1 else f"{n}. {nom}"
                               for n, nom, w in inds]
        entetes += ["Ajustement", "Clause R", "S", "Modalité", "Confiance", "Justification (question)", "Sources"]
        lignes = []
        for p in partis:
            rp = {int(r["n_indicateur"]): r for r in rq if r["parti"] == p}
            ligne = [p]
            for n, _, _ in inds:
                r = rp[n]
                if r["M"] == "":
                    ligne.append("—")
                    continue
                m, o = int(r["M"]), int(r["O"])
                etoile = "*" if r["imputee"] == "1" else ""
                ligne.append(f"{m}/{o:+d}{etoile} → {seuil(o * (1 + m / 3))}")
            x = rp[inds[0][0]]
            pr = pos[(q, p)]
            ids = [s.strip() for s in pr["sources"].split(";") if s.strip()]
            utilisees.update(ids)
            ligne += [float(x["ajustement"]) or "", "oui" if x["rev"] == "1" else "", float(x["S"]),
                      x["modalite_actuelle"], pr["confiance"], pr["justification"], " ; ".join(ids)]
            lignes.append(ligne)
        feuille(wb, q, entetes, lignes, [8] + [20] * len(inds) + [11, 9, 7, 9, 10, 60, 30])
    lignes = [[i, sources[i]["type"], sources[i]["titre"], sources[i]["auteur_ou_media"],
               sources[i]["date"], sources[i]["url"]]
              for i in sorted(utilisees, key=lambda s: (s[0], int("".join(c for c in s if c.isdigit()) or 0)))]
    ws = feuille(wb, "Sources", ["Identifiant", "Type", "Titre", "Auteur ou média", "Date", "Lien"], lignes,
                 [11, 12, 80, 28, 12, 60])
    for row in ws.iter_rows(min_row=2, min_col=6, max_col=6):
        for c in row:
            if str(c.value).startswith("http"):
                c.hyperlink = c.value
    with tempfile.TemporaryDirectory() as tmp:
        xlsx = Path(tmp) / "positions_indicateurs.xlsx"
        wb.save(xlsx)
        subprocess.run(["soffice", "--headless", "--convert-to", "ods", "--outdir", str(ALT), str(xlsx)],
                       check=True, capture_output=True)
    print(ALT / "positions_indicateurs.ods", f"({len(questions)} questions, {len(lignes)} sources citées)")


if __name__ == "__main__":
    main()
