"""Version 4 : contrôle donnees_alt/questions_v4.yaml et écrit notice/notice_v4.odt.

Un indicateur d'origine = une question à 4 réponses graduées (A à D). Les lettres de
donnees/positions.csv sont la référence : le script compare, il ne reclasse pas.
Usage, depuis application_test/ : python3 scripts_alt/generer_notice_v4.py [--odt] [--nom=fichier.odt] [--force]
"""
import csv
import itertools
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
CODE = {"A": -2, "B": -1, "C": 1, "D": 2}
SIGLES = ["LO", "LFI", "PCF", "ECO", "PP", "LFH", "REN", "HOR", "LR", "NE", "DLF", "RN", "REC"]
STATUTS = {"", "imputée", "à vérifier", "clause"}


def charger():
    D = yaml.safe_load((RACINE / "donnees_alt" / "questions_v4.yaml").read_text(encoding="utf-8"))
    S = {r["id"]: r for r in csv.DictReader(open(RACINE / "donnees" / "sources.csv", encoding="utf-8"))}
    R = {(r["question"], r["parti"]): r["modalite"]
         for r in csv.DictReader(open(RACINE / "donnees" / "positions.csv", encoding="utf-8"))}
    return D, S, R


def controler(D, S):
    err, seuls = [], []
    for st in D.values():
        for q in st["questions"]:
            i = q["id"]
            if len(q["question"]) > 120:
                err.append(f"{i} : question trop longue")
            if list(q["partis"]) and set(q["partis"]) != set(SIGLES):
                err.append(f"{i} : partis {set(q['partis']) ^ set(SIGLES)}")
            for l in "ABCD":
                if len(q[l]) > 130:
                    err.append(f"{i}{l} : {len(q[l])} caractères")
                n = [p for p, v in q["partis"].items() if v[0] == l]
                if len(n) < 2:
                    seuls.append(f"{i}{l} : {n}")
            if not q.get("cadre"):
                err.append(f"{i} : cadre absent")
            else:
                err += [f"{i} cadre : source {s} absente" for s in q["cadre"][2].split(";") if s not in S]
            for p, (l, statut, motif, src) in q["partis"].items():
                if l not in CODE or statut not in STATUTS or not motif:
                    err.append(f"{i} {p} : {l} {statut}")
                err += [f"{i} {p} : source {s} absente" for s in src.split(";") if s not in S]
    return err, seuls


def comparer(D, R):
    """Moyenne des codes par sous-thème, et paires de partis inversées par rapport aux lettres."""
    out = {}
    for k, st in D.items():
        moy = {p: sum(CODE[q["partis"][p][0]] for q in st["questions"]) / len(st["questions"]) for p in SIGLES}
        inv = [(p, r) for p, r in itertools.permutations(SIGLES, 2)
               if R[k, p] < R[k, r] and moy[p] > moy[r] + 1e-9]
        paires = sum(R[k, p] < R[k, r] for p, r in itertools.permutations(SIGLES, 2))
        out[k] = moy, inv, paires
    return out


def fr(x):
    return f"{x:+.2f}".replace(".", ",").replace("-", "−")


def liens(src, S):
    return ", ".join(f"[{s}]({S[s]['url']})" if S[s]["url"] else s for s in src.split(";"))


def markdown(D, S, R):
    L = ["---", 'title: "Version 4 : questions graduées, test sur l\'économie"', "lang: fr-FR",
         "toc-title: Table des matières", "---", "",
         "# Mode d'emploi", "",
         "Chaque indicateur d'origine devient une question. Les quatre réponses vont d'un pôle (A) à l'autre (D), "
         "sur un seul sujet. Les partis sont indiqués pour la relecture ; ils ne seront pas montrés au répondant.", "",
         "Les lettres de la version actuelle restent la référence. Le tableau « Comparaison » montre seulement si les "
         "nouvelles questions vont dans le même sens.", "",
         "Le **cadre de référence** décrit la situation actuelle. Un parti qui ne veut rien changer est placé sur la "
         "réponse qui y correspond.", "",
         "- **imputée** : position déduite, faute de source directe dans la base.",
         "- **à vérifier** : source indirecte, ancienne, ou qui ne correspond qu'en partie à la réponse.",
         "- **clause** : clause révolutionnaire de Lutte ouvrière.", ""]
    C = comparer(D, R)
    for k, st in D.items():
        L += [f"\n# {k}. {st['titre']}\n"]
        for q in st["questions"]:
            L += [f"\n## {q['id']} {q['question']}\n", f"*Indicateur : {q['indicateur']}. {q['dimension']}*\n",
                  f"**(?)** {q['aide']}\n"]
            if q.get("cadre"):
                txt, rep, src = q["cadre"]
                L.append(f"**Cadre de référence (situation actuelle) :** {txt} *Réponse correspondante : {rep}.* "
                         f"Sources : {liens(src, S)}\n")
            for l in "ABCD":
                ps = ", ".join(p + ("" if not v[1] else f" ({v[1]})") for p, v in q["partis"].items() if v[0] == l)
                L.append(f"- **{l}.** {q[l]} — *{ps}*")
            L += ["", "| Parti | Rép. | Position retenue | Sources |", "|:---|:---|:------------------------|:------|"]
            for p in sorted(SIGLES, key=lambda p: (q["partis"][p][0], SIGLES.index(p))):
                l, statut, motif, src = q["partis"][p]
                L.append(f"| {p} | {l} | {motif}{f' **({statut})**' if statut else ''} | {liens(src, S)} |")
            if q["remarques"]:
                L += ["", "**Remarques**", ""] + [f"- {r}" for r in q["remarques"]]
            L += ["", "**Vos remarques :**", ""]
        moy, inv, paires = C[k]
        n = [q["id"] for q in st["questions"]]
        L += [f"\n## {k} Comparaison avec les lettres d'origine\n",
              "| Parti | Lettre d'origine | " + " | ".join(n) + " | Moyenne |", "|" + ":---|" * (len(n) + 3)]
        for p in sorted(SIGLES, key=lambda p: (R[k, p], moy[p])):
            L.append(f"| {p} | {R[k, p]} | " + " | ".join(q["partis"][p][0] for q in st["questions"]) + f" | {fr(moy[p])} |")
        L += ["", f"Paires de partis dans l'ordre inverse des lettres d'origine : {len(inv)} sur {paires}"
              + (" (" + ", ".join(f"{a} après {b}" for a, b in inv) + ")." if inv else "."), ""]
    return "\n".join(L)


def main():
    D, S, R = charger()
    err, seuls = controler(D, S)
    st = [v[1] for t in D.values() for q in t["questions"] for v in q["partis"].values()]
    print(sum(len(t["questions"]) for t in D.values()), "questions ;", len(st), "placements ;",
          st.count("imputée"), "imputés ;", st.count("à vérifier"), "à vérifier")
    print("erreurs :", err or "aucune", "| réponses à moins de deux partis :", seuls or "aucune")
    for k, (moy, inv, paires) in comparer(D, R).items():
        print(k, " ".join(f"{p}[{R[k, p]}]{fr(moy[p])}" for p in sorted(SIGLES, key=moy.get)))
        print("  inversions :", len(inv), "/", paires, inv)
    if err or "--odt" not in sys.argv:
        return 1 if err else 0
    nom = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--nom=")), "notice_v4.odt")
    cible = RACINE / "notice" / nom
    if cible.exists() and "--force" not in sys.argv:
        print(cible, "existe déjà : --force pour l'écraser")
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        md = Path(tmp) / "n.md"
        md.write_text(markdown(D, S, R), encoding="utf-8")
        subprocess.run(["pandoc", str(md), "--toc", "--toc-depth=2", "-s", "-o", str(cible)], check=True)
    subprocess.run([sys.executable, str(Path(__file__).with_name("remplir_table.py")), str(cible)], check=True)
    print(cible)
    return 0


if __name__ == "__main__":
    sys.exit(main())
