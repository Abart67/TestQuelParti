# -*- coding: utf-8 -*-
"""
Contrôle les données et affiche un rapport de cohérence.

À lancer après toute modification de donnees/ :
    python scripts/valider.py            # rapport complet
    python scripts/valider.py --court    # erreurs et avertissements seulement

Code de sortie 1 en cas d'erreur bloquante (l'application ne doit pas être publiée).
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
import moteur as m  # noqa: E402

# Correspondance avec le Chapel Hill Expert Survey 2024 (donnees/validation/ches2024_france.csv).
# PP n'y figure pas : le PS, allié de Place publique aux européennes 2024, sert d'approximation.
CHES_PARTIS = {"PCF": "PCF", "PP": "PS", "ECO": "LE/EELV", "LR": "LR", "RN": "RN",
               "REN": "RE", "LFI": "FI", "REC": "REC", "HOR": "Horizons"}
CHES_AXES = {"eco": ("lrecon", 1), "soc": ("galtan", 1), "ecol": ("environment", 1),
             "reg": ("civlib_laworder", 1), "int": ("eu_position", 1)}


def spearman(x, y):
    return pd.Series(x).rank().corr(pd.Series(y).rank())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--court", action="store_true")
    a = ap.parse_args()

    d = m.charger(RACINE / "donnees")
    err, avert = m.valider(d)
    print(f"Questions : {len(d.qids)} | partis : {len(d.sigles)} | sources : {len(d.sources)}")
    print(f"\nERREURS BLOQUANTES ({len(err)})")
    for e in err:
        print("  ✗", e)
    print(f"\nAVERTISSEMENTS ({len(avert)})")
    for w in avert:
        print("  !", w)
    if err:
        sys.exit(1)
    if a.court:
        return

    conf = d.positions_long["confiance"].value_counts()
    nc = (d.positions_long["modalite"].str.strip() == "").sum()
    print(f"\nConfiance des codages : {conf.to_dict()} ; non codés : {nc}")

    print("\nPOIDS DES QUESTIONS DANS LA DISTANCE (somme = 1)")
    print(d.poids.round(3).to_string())

    fam = m.classification(d)
    print(f"\nFAMILLES ({d.params['classification']['methode']}, {d.params['classification']['nb_familles']} familles, "
          f"base : {d.params['classification'].get('base', 'reponses')})")
    for f in dict.fromkeys(fam):
        print(f"  {f} : {', '.join(fam[fam == f].index)}")
    q = m.qualite_classification(d)
    if q:
        print("  ", q)

    print("\nCONTRÔLE : chaque parti, pris comme répondant, est rattaché à sa propre famille")
    for p in d.sigles:
        r = m.rattacher(d, d.valeurs.loc[p].to_numpy(float), fam)
        flag = "OK" if r["famille"] == fam[p] and not r["hybride"] else "À VÉRIFIER"
        print(f"  {p:4s} -> {r['famille']} (hybride={r['hybride']}) {flag}")

    ax = m.axes_partis(d)
    print("\nPOSITIONS DES PARTIS SUR LES AXES (-1 à +1)")
    print(ax.round(2).to_string())

    print("\nPOUVOIR DISCRIMINANT (η² : part de variance expliquée par les familles)")
    eq = pd.Series({qq: m.eta_carre(d.valeurs[qq], fam) for qq in d.qids}).round(2)
    print("  questions :", eq.to_dict())
    print("  axes      :", {k: round(m.eta_carre(ax[k], fam), 2) for k in ax})

    C = d.valeurs.corr(method="spearman")
    red = [(i, j, round(float(C.loc[i, j]), 2)) for i in d.qids for j in d.qids
           if i < j and d.theme_de[i] == d.theme_de[j] and C.loc[i, j] > 0.95]
    print("\nREDONDANCE (corrélation > 0,95 entre deux questions d'un même thème) :", red or "aucune")

    ches_path = RACINE / "donnees" / "validation" / "ches2024_france.csv"
    if ches_path.exists():
        ches = pd.read_csv(ches_path).set_index("party")
        print("\nVALIDATION EXTERNE : corrélation de rang (Spearman) avec le CHES 2024")
        for axe, (col, sens) in CHES_AXES.items():
            x = [ax.loc[p, axe] for p in CHES_PARTIS]
            y = [sens * ches.loc[c, col] for c in CHES_PARTIS.values()]
            r = spearman(x, y)
            alerte = "" if r >= 0.7 else "  <- à examiner"
            print(f"  {axe:5s} ~ {col:16s} rho = {r:.2f}{alerte}")


if __name__ == "__main__":
    main()
