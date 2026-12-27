"""Écrit un prompt autonome par thème pour le mode IA de Google (sans fichier joint, le modèle cherche ses sources).

Usage, depuis application_test/ : python3 scripts_alt/generer_prompts_google.py DOSSIER
Gabarit : donnees_alt/prompt_google.md. Cadres, axes, questions et réponses : les mêmes que dans les dossiers
de contre-expertise. Aucune de nos notes n'y figure.
"""
import re
import sys
from pathlib import Path

import yaml

import exporter_contre_expertise as e


def propre(t):
    """Retire les renvois internes (identifiants de sources, numéros d'autres questions)."""
    t = re.sub(r"\s*\((?:[PR]\d+(?:, | à | et )?)+\)", "", t)
    t = re.sub(r"\s*[:;]\s*[PR]\d+(?:(?:, | à | et )[PR]\d+)*", "", t)
    t = re.sub(r"\s*\(Q\d+[^)]*\)|\s*Le contrôle de la police \(IGPN\) sert d'ajustement\.", "", t)
    t = re.sub(r"\s*Charge croisée[^.]*\.", "", t)
    t = re.sub(r"\s*O mesure [^.]*\.|^Droit en vigueur fin 2026 : |\s*; accord de coalition LFI-Écologistes[^;]*", "", t)
    t = t.replace("« flat tax » à 30 %", "« flat tax » à 31,4 %").strip()
    return t[0].upper() + t[1:]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sortie = Path(sys.argv[1])
    sortie.mkdir(parents=True, exist_ok=True)
    e.CONTENU = yaml.safe_load(open(e.RACINE / "donnees_alt/notice_contenu.yaml", encoding="utf-8"))
    e.CADRE, e.REPONSES = e.cadres(), e.questions()
    gabarit = (e.RACINE / "donnees_alt/prompt_google.md").read_text(encoding="utf-8")
    partis = "\n".join(f"{s} : {n}" for s, n in e.PARTIS.items())
    for q in yaml.safe_load(open(e.RACINE / "donnees/questions.yaml", encoding="utf-8"))["questions"]:
        i = q["id"]
        c = e.CONTENU[i]
        axe = e.lire_axe(c) + ("\nHors sujet : " + c["hors_champ"] if c.get("hors_champ") else "")
        qs = []
        for n in range(1, len(c["indicateurs"]) + 1):
            if (i, n) not in e.REPONSES:  # question retirée
                continue
            x = e.REPONSES[i, n]
            qs.append(f"{i}.{n} {x['question']}")
            qs += [f"{a} ({v}) {x[a]}" for a, v in zip("ABCD", ("-2", "-1", "1", "2"))]
        t = gabarit
        for cle, v in dict(titre=q["titre_court"] + " : " + q["question"], partis=partis, cadre=propre(c.get("cadre") or e.CADRE[i]),
                           axe=propre(axe), questions="\n".join(qs), q=i).items():
            t = t.replace("{" + cle + "}", v)
        assert not re.search(r"\{\w+\}|\b[PR]\d{2,4}\b", t), (i, re.findall(r"\{\w+\}|\b[PR]\d{2,4}\b", t))
        (sortie / f"{i}_google.txt").write_text(t, encoding="utf-8")
        print(i, len(qs) // 5, "questions,", len(t), "caractères")


if __name__ == "__main__":
    main()
