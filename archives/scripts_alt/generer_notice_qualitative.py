"""Génère la notice qualitative (.odt) : questions, modalités, cadre de référence, indicateurs.

Le fichier .odt est ensuite la référence de rédaction et de correction de l'utilisateur :
le script refuse de l'écraser sans --force.

Usage, depuis application_test/ : python3 scripts_alt/generer_notice_qualitative.py [--force]
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "notice" / "notice_qualitative.odt"

INTRO = """
## Mode d'emploi

Ce document est la référence qualitative du questionnaire. Il décrit, question par question, le
texte vu par le répondant (question, modalités et précisions, repris de `donnees/questions.yaml`),
le cadre de référence à partir duquel les partis sont positionnés (niveau 0), l'axe mesuré et les
indicateurs.

Pour corriger : modifiez le texte dans ce document (de préférence avec le suivi des modifications),
puis renvoyez-le. Les changements sont reportés dans les fichiers de codage après votre accord.
Limites des libellés : question de 120 caractères au plus, modalité de 130, précisions de 400 à
l'usage (certaines précisions actuelles sont plus longues).

Les explications des indicateurs sont des formulations proposées, à relire : le codage
lui-même reste celui de `METHODOLOGIE.md`. La cote de chaque parti figure dans
`donnees_alt/positions_indicateurs.ods`.

## Notation et lien avec les sources

Chaque parti reçoit sur chaque indicateur deux notes : **M** (0 à 3), radicalité de l'outil par
rapport au droit en vigueur, et **O** (−3 à +3), sens et ampleur du changement voulu sur l'axe.
Le score d'une question est S = (Ō + ajustement) × (1 + M̄ / 3). Les seuils sont : A si S ≥ 4 ;
B si 1,5 ≤ S < 4 ; C si −2,25 < S < 1,5 ; D si S ≤ −2,25, avec des ajustements de classement
quand une modalité serait vide ou occupée par un seul parti. Une note imputée (sans source
directe) est signalée par un astérisque.

Le lien entre un parti et ses références est porté par `donnees/positions.csv` : une ligne par
couple parti et question, avec la modalité, la confiance, une justification et les identifiants de
sources (par exemple P82 ; R02). Chaque identifiant renvoie à une ligne de `donnees/sources.csv`
(type, titre, auteur, date, lien, questions et partis concernés). Ce lien n'existe qu'au niveau de la
question : les notes par indicateur ne sont pas rattachées à des sources une par une.
"""


def cadres():
    """Cadre de référence de chaque question, extrait de METHODOLOGIE.md."""
    texte = (RACINE / "METHODOLOGIE.md").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"\*\*Exemple : (Q\d+) [^*]*\*\* \(", texte):
        i, prof = m.end(), 1
        while prof:
            prof += {"(": 1, ")": -1}.get(texte[i], 0)
            i += 1
        bloc = " ".join(texte[m.end():i - 1].split())
        out[m.group(1)] = re.sub(r"^cadre (de référence :|de fin 2026 :|au [^:]+:)\s*", "", bloc)
    return out


def phrase(s):
    s = s.strip()
    return s[0].upper() + s[1:] + ("" if s.endswith((".", "!", "?")) else ".")


def markdown():
    qy = yaml.safe_load((RACINE / "donnees" / "questions.yaml").read_text(encoding="utf-8"))
    contenu = yaml.safe_load((RACINE / "donnees_alt" / "notice_contenu.yaml").read_text(encoding="utf-8"))
    cadre = cadres()
    themes = {t["id"]: t["nom"] for t in qy["themes"]}
    L = ["---", 'title: "Cartographie politique : notice qualitative"',
         "lang: fr-FR", "toc-title: Table des matières", "---", INTRO]
    for theme, nom in themes.items():
        L.append(f"\n# {nom}\n")
        for q in [q for q in qy["questions"] if q["theme"] == theme]:
            c = contenu[q["id"]]
            L.append(f"\n## {q['id']}. {q['titre']}\n")
            L.append(f"**Question posée :** {q['question']}\n")
            L.append(f"**Cadre de référence (niveau 0) :** {phrase(c.get('cadre') or cadre[q['id']])}\n")
            L.append(f"**Axe mesuré :** {phrase(c['axe'])}\n")
            if c.get("hors_champ"):
                L.append(f"**Hors champ :** {phrase(c['hors_champ'])}\n")
            L.append("### Modalités\n")
            for code, mod in q["modalites"].items():
                L.append(f"**{code}.** {mod['libelle']}\n")
                if mod.get("detail"):
                    L.append(f"*Précisions :* {' '.join(mod['detail'].split())}\n")
            L.append("### Indicateurs\n")
            for k, (nom_ind, mesure, plus, moins) in enumerate(c["indicateurs"], 1):
                L.append(f"**{k}. {nom_ind}** : {phrase(mesure)}\n")
                L.append(f"- Vers A : {phrase(plus)}\n- Vers D : {phrase(moins)}\n")
    return "\n".join(L)


def main():
    if SORTIE.exists() and "--force" not in sys.argv:
        print(f"{SORTIE} existe déjà (il contient peut-être vos corrections) : --force pour l'écraser.")
        return 1
    SORTIE.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        md = Path(tmp) / "notice.md"
        md.write_text(markdown(), encoding="utf-8")
        subprocess.run(["pandoc", str(md), "--toc", "--toc-depth=2", "-s", "-o", str(SORTIE)], check=True)
    subprocess.run([sys.executable, str(Path(__file__).with_name("remplir_table.py")), str(SORTIE)], check=True)
    print(SORTIE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
