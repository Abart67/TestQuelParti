# -*- coding: utf-8 -*-
"""
Génère NOTICE_CODAGE.md à partir de donnees/ (questions, positions, sources).

La notice n'est jamais modifiée à la main : on modifie positions.csv ou sources.csv,
puis on relance :
    python scripts/generer_notice.py
"""
import sys
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
import moteur as m  # noqa: E402

PICTO = {"solide": "●●", "faible": "●○", "non classé": "—"}


def main():
    d = m.charger(RACINE / "donnees")
    err, _ = m.valider(d)
    if err:
        print("Données invalides, notice non générée :")
        for e in err:
            print("  ✗", e)
        sys.exit(1)
    pl = d.positions_long.set_index(["question", "parti"])
    cites = set()
    L = []
    L.append("# Notice de codage des positions des partis\n")
    L.append(f"*Générée automatiquement le {date.today():%d/%m/%Y} à partir de `donnees/`. "
             "Ne pas modifier ce fichier à la main : modifier `donnees/positions.csv` puis relancer "
             "`python scripts/generer_notice.py`.*\n")
    L.append("## Méthode de codage\n")
    L.append(
        "Chaque parti reçoit, pour chaque sous-indicateur, la position dont il est le plus proche. L'orientation "
        "(A = −2, B = −1, C = 1, D = 2) donne la lettre ; les moyens notent la force de l'outil proposé sur la "
        "même échelle. Note = 0,75 × orientation + 0,25 × moyens. Un parti non classé sur un sous-indicateur est "
        "ignoré dans les calculs qui le concernent.\n")
    L.append("Confiance : **●● solide** — source directe de 2025 ou 2026 ; **●○ faible** — position déduite, "
             "plus ancienne ou indirecte.\n")
    L.append("Les comparateurs Repère 2027 et Voter en 2027 sont des sources secondaires : ils citent, pour "
             "chaque position, la source primaire datée (programme, entretien, discours), consultable "
             "depuis leurs pages.\n")

    for t in d.themes:
        L.append(f"## {t['nom']}\n")
        for q in [q for q in d.questions if q["theme"] == t["id"]]:
            L.append(f"### {q['id']}. {q['titre_court']}\n")
            L.append(f"*{q['question']}*\n")
            for lettre, mod in q["modalites"].items():
                L.append(f"- **{lettre}** — {mod['libelle']}")
            L.append("")
            L.append("| Parti | Position | Moyens | Confiance | Justification | Sources |")
            L.append("|---|---|---|---|---|---|")
            for p in d.sigles:
                r = pl.loc[(q["id"], p)]
                src = [s.strip() for s in r["sources"].split(";") if s.strip()]
                cites.update(src)
                mod = r["modalite"].strip() or "non classé"
                just = r["justification"].replace("|", "/")
                L.append(f"| {p} | {mod} | {r['moyens'] or '—'} | {PICTO[r['confiance']]} | {just} | {', '.join(src) or '—'} |")
            L.append("")

    L.append("## Sources citées\n")
    for sid in sorted(cites):
        s = d.sources.loc[sid]
        L.append(f"- **{sid}** — {s['auteur_ou_media']}, « {s['titre']} » ({s['date']}). <{s['url']}>")
    L.append("")
    lit = [i for i in d.sources.index if d.sources.loc[i, "type"] in ("litterature", "etude")]
    L.append("## Références méthodologiques\n")
    for sid in lit:
        s = d.sources.loc[sid]
        L.append(f"- **{sid}** — {s['auteur_ou_media']} ({s['date']}), *{s['titre']}*. <{s['url']}>")
    L.append("")
    (RACINE / "NOTICE_CODAGE.md").write_text("\n".join(L), encoding="utf-8")
    print(f"NOTICE_CODAGE.md générée ({len(cites)} sources citées).")


if __name__ == "__main__":
    main()
