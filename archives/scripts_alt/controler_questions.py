"""Contrôle donnees_alt/questions_alt.txt et écrit positions_alt.csv + le .odt de relecture.

Vérifie : 68 indicateurs, longueurs (question 120, option 140), 13 partis placés une fois,
options vides ou à un seul parti, écarts de camp avec les notes M/O.
Usage, depuis application_test/ : python3 scripts_alt/controler_questions.py [--odt]
"""
import csv
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
ALT = RACINE / "donnees_alt"
CODE = {"A": -2, "B": -1, "C": 1, "D": 2}
SIGLES = ["LO", "LFI", "PCF", "ECO", "PP", "LFH", "REN", "HOR", "LR", "NE", "DLF", "RN", "REC"]


def lire():
    out, cur = {}, None
    for l in (ALT / "questions_alt.txt").read_text(encoding="utf-8").splitlines():
        if not l.strip() or l.startswith("#"):
            continue
        m = re.match(r"\[(Q\d+\.\d+)\] (.+)", l)
        if m:
            cur = out[m.group(1)] = dict(question=m.group(2), options={}, partis={})
            continue
        texte, partis = l[2:].split(" | ")
        cur["options"][l[0]] = texte.strip()
        for t in partis.split():
            doute, t = t.endswith("?"), t.rstrip("?")
            rev = t == "LOR"
            t = "LO" if rev else t
            assert t in SIGLES and t not in cur["partis"], (l, t)
            cur["partis"][t] = (l[0], rev, doute)
    return out


def main():
    Q = lire()
    notes = {}
    for r in csv.DictReader(open(ALT / "notes_indicateurs.csv", encoding="utf-8")):
        notes[(f"{r['question']}.{r['n_indicateur']}", r["parti"])] = r
    nom = {k[0]: r["indicateur"] for k, r in notes.items()}
    err = [f"indicateurs manquants ou en trop : {set(nom) ^ set(Q)}"] if set(nom) != set(Q) else []
    seuls, camp, lignes = [], [], []
    for i, q in Q.items():
        if len(q["question"]) > 120:
            err.append(f"{i} question : {len(q['question'])} caractères")
        for l, t in q["options"].items():
            if len(t) > 140:
                err.append(f"{i}{l} : {len(t)} caractères")
            n = [p for p, v in q["partis"].items() if v[0] == l]
            if len(n) < 2:
                seuls.append(f"{i}{l} : {' '.join(n) or 'vide'}")
        if set(q["partis"]) != set(SIGLES):
            err.append(f"{i} partis : {set(SIGLES) ^ set(q['partis'])}")
        for p in SIGLES:
            l, rev, doute = q["partis"][p]
            r = notes[(i, p)]
            o = int(r["O"]) if r["O"] else 0
            if o * CODE[l] > 0:
                camp.append(f"{i} {p} (O={o:+d}, option {l})")
            lignes.append([i, nom[i], p, l, CODE[l], int(rev), r["imputee"] or 1, int(doute)])
    with open(ALT / "positions_alt.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["question", "indicateur", "parti", "option", "code", "clause_R", "note_imputee", "a_verifier"])
        w.writerows(lignes)
    print(len(Q), "questions ;", len(lignes), "placements ;", sum(l[5] for l in lignes), "clause R ;",
          sum(l[7] for l in lignes), "à vérifier")
    print("erreurs :", err or "aucune")
    print("options à un seul parti :", seuls or "aucune")
    print("changement de camp par rapport aux notes :", camp or "aucun")
    if "--odt" in sys.argv and not err:
        odt(Q, nom)
    return 1 if err else 0


def odt(Q, nom):
    cible = RACINE / "notice" / "propositions_questions.odt"
    if cible.exists() and "--force" not in sys.argv:
        print(cible, "existe déjà : --force pour l'écraser")
        return
    qy = yaml.safe_load((RACINE / "donnees" / "questions.yaml").read_text(encoding="utf-8"))
    L = ["---", 'title: "Nouvelles questions : propositions à valider"', "lang: fr-FR",
         "toc-title: Table des matières", "---", "",
         "Chaque indicateur devient une question à quatre réponses, codées de A (−2) à D (+2). Les partis "
         "sont indiqués pour la relecture et ne seront pas montrés au répondant.", "",
         "Signes : **(R)** clause « position révolutionnaire », Lutte ouvrière étant hors du cadre de la "
         "question ; **?** placement à vérifier, faute de source directe ou parce que l'option ne "
         "correspond qu'en partie.", ""]
    for t in qy["themes"]:
        L.append(f"\n# {t['nom']}\n")
        for s in [s for s in qy["questions"] if s["theme"] == t["id"]]:
            L.append(f"\n## {s['id']}. {s['titre']}\n")
            for i, q in Q.items():
                if i.split(".")[0] != s["id"]:
                    continue
                L.append(f"\n### {i} {q['question']}\n")
                L.append(f"*Indicateur : {nom[i]}*\n")
                for l, texte in q["options"].items():
                    ps = ", ".join(p + (" (R)" if v[1] else "") + (" ?" if v[2] else "")
                                   for p, v in q["partis"].items() if v[0] == l)
                    L.append(f"- **{l}.** {texte} — *{ps}*")
                L.append("")
    with tempfile.TemporaryDirectory() as tmp:
        md = Path(tmp) / "p.md"
        md.write_text("\n".join(L), encoding="utf-8")
        subprocess.run(["pandoc", str(md), "--toc", "--toc-depth=2", "-s", "-o", str(cible)], check=True)
    subprocess.run([sys.executable, str(Path(__file__).with_name("remplir_table.py")), str(cible)], check=True)
    print(cible)


if __name__ == "__main__":
    sys.exit(main())
