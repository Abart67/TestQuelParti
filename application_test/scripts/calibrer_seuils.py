# -*- coding: utf-8 -*-
"""
Calibre les seuils du « Profil hybride » par simulation.

Deux populations de répondants fictifs sont générées à partir des positions des partis :
  - cohérents : profil d'un parti, chaque réponse étant déplacée d'un cran (±1) avec une
    probabilité de 35 % ; ils doivent être rattachés à la famille de ce parti, sans « hybride » ;
  - contradictoires : réponses économiques et écologiques d'un parti, réponses sociétales,
    régaliennes et internationales d'un parti d'une famille éloignée (et inversement) ;
    ils doivent être signalés « Profil hybride ».
Une population de réponses tirées au hasard est aussi décrite, à titre indicatif.

Règle de choix : parmi les couples (ecart_min, distance_max) qui détectent au moins 85 % des
profils contradictoires, retenir celui qui classe le mieux les profils cohérents (on préfère
un faux « cohérent » rare à un « hybride » injustifié, plus frustrant pour l'utilisateur).
Il n'écrit rien : reporter les valeurs retenues dans donnees/parametres.yaml (profil_hybride).

Usage : python scripts/calibrer_seuils.py [--n 150] [--graine 1] [--detection-min 0.85]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
import moteur as m  # noqa: E402


def simuler(d, n, rng):
    fam = m.classification(d)
    k = d.nmod.astype(int)
    themes = np.array([d.theme_de[q] for q in d.qids])
    base = {}
    for p in d.sigles:
        r = d.rangs.loc[p].to_numpy(float).copy()
        # questions non codées : modalité la plus fréquente dans la famille du parti
        for j in np.where(np.isnan(r))[0]:
            fr = d.rangs.loc[fam[fam == fam[p]].index].iloc[:, j].dropna()
            r[j] = np.floor(fr.median() + 0.5) if len(fr) else (k[j] - 1) / 2
        base[p] = np.floor(r + 0.5)

    def valeurs(r):
        return np.array([float(m.valeur_rang(d, x, kk)) for x, kk in zip(r, k)])

    def bruiter(r, prob):
        r = r.copy()
        for j in range(len(r)):
            if rng.random() < prob:
                r[j] = np.clip(r[j] + rng.choice([-1, 1]), 0, k[j] - 1)
        return valeurs(r)

    coh = [(bruiter(base[p], 0.35), fam[p]) for p in d.sigles for _ in range(n)]

    # familles éloignées : distance moyenne entre familles supérieure à la médiane
    D = m.matrice_distances(d)
    fams = sorted(fam.unique())
    dff = {(a, b): D.loc[fam[fam == a].index, fam[fam == b].index].to_numpy().mean()
           for a in fams for b in fams if a < b}
    seuil = np.median(list(dff.values()))
    eloignees = [ab for ab, v in dff.items() if v >= seuil]
    eco_like = np.isin(themes, ["eco", "ecol"])
    contra = []
    per = max(1, n * len(d.sigles) // (2 * len(eloignees)))
    for a, b in eloignees:
        pa, pb = list(fam[fam == a].index), list(fam[fam == b].index)
        for _ in range(per):
            p1, p2 = rng.choice(pa), rng.choice(pb)
            for x, y in ((p1, p2), (p2, p1)):
                r = np.where(eco_like, base[x], base[y])
                contra.append(bruiter(r, 0.15))
    alea = [valeurs(rng.integers(0, k)) for _ in range(n * len(d.sigles))]
    return fam, coh, contra, alea


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=150, help="répondants simulés par parti")
    ap.add_argument("--graine", type=int, default=1)
    ap.add_argument("--detection-min", type=float, default=0.85,
                    help="part minimale de profils contradictoires à signaler comme hybrides")
    a = ap.parse_args()
    rng = np.random.default_rng(a.graine)
    d = m.charger(RACINE / "donnees")
    fam, coh, contra, alea = simuler(d, a.n, rng)

    # Pré-calcul : distances aux familles pour accélérer la grille
    def feats(V):
        out = []
        for v in V:
            r = m.rattacher(d, v, fam)
            out.append((r["ecart"], r["distance_min"], r["famille"]))
        return out
    Fc, Fx, Fa = feats([v for v, _ in coh]), feats(contra), feats(alea)
    vrai = [f for _, f in coh]

    lignes = []
    for e in np.round(np.arange(0.005, 0.081, 0.005), 3):
        for dm in np.round(np.arange(0.12, 0.42, 0.02), 2):
            hyb = lambda t: t[0] < e or t[1] > dm  # noqa: E731
            sens = np.mean([(not hyb(t)) and t[2] == f for t, f in zip(Fc, vrai)])
            spec = np.mean([hyb(t) for t in Fx])
            lignes.append({"ecart_min": e, "distance_max": dm, "coherents_bien_classes": sens,
                           "contradictoires_hybrides": spec, "aleatoires_hybrides": np.mean([hyb(t) for t in Fa]),
                           "exactitude_equilibree": (sens + spec) / 2})
    g = pd.DataFrame(lignes)
    ok = g[g.contradictoires_hybrides >= a.detection_min]
    best = (ok if len(ok) else g).sort_values(
        ["coherents_bien_classes", "contradictoires_hybrides"], ascending=False).iloc[0]
    actuel = g[(g.ecart_min == d.params["profil_hybride"]["ecart_min"]) &
               (g.distance_max == d.params["profil_hybride"]["distance_max"])]
    print(f"Répondants simulés : {len(coh)} cohérents, {len(contra)} contradictoires, {len(alea)} aléatoires\n")
    print(f"Seuils proposés (détection des profils contradictoires ≥ {a.detection_min:.0%}) :")
    print(best.round(3).to_string())
    if len(actuel):
        print("\nSeuils actuels (parametres.yaml) :")
        print(actuel.iloc[0].round(3).to_string())
    print("\nMeilleurs couples :")
    print(g.sort_values("exactitude_equilibree", ascending=False).head(8).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
